#!/usr/bin/env python3
"""Valide la structure des plugins du dépôt, leurs skills et leurs agents.

Chaque dossier de `plugins/` qui porte un `.claude-plugin/plugin.json` est un
plugin. Il contient des skills (`skills/`), des agents (`agents/`), ou les deux.

Sans dépendance externe. Utilisation :

    python scripts/validate_structure.py
    python scripts/validate_structure.py --strict   # les avertissements deviennent bloquants
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE_FILE = ROOT / ".claude-plugin" / "marketplace.json"
PLUGINS_DIR = ROOT / "plugins"
# Un plugin qui a son propre CHANGELOG.md y suit sa version ; sinon, celui de la racine.
CHANGELOG_FILE = ROOT / "CHANGELOG.md"
RESERVED_PLUGIN_PREFIXES = ("claude-", "anthropic-")
RELEASE_HEADING = re.compile(r"^## \[(\d+\.\d+\.\d+)\]", re.M)

NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
VERSION_PATTERN = re.compile(r"^\d+\.\d+\.\d+$")
UPDATED_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
NAME_MAX_LENGTH = 64
DESCRIPTION_MIN_LENGTH = 40
DESCRIPTION_MAX_LENGTH = 1024
EM_DASH = "—"
# Les seules clés de premier niveau qu'acceptent claude.ai et l'API Skills.
PORTABLE_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
# Clés d'un agent que Claude Code ignore quand l'agent vient d'un plugin.
PLUGIN_AGENT_UNSUPPORTED_KEYS = {"hooks", "mcpServers", "permissionMode"}

# Niveaux d'autonomie, déclarés par `metadata.autonomie` dans chaque skill.
AUTONOMIES = ["N1", "N2", "N3"]
# Plafond par plugin. Un plugin listé ici exige `metadata.autonomie` sur chaque
# skill et une ligne `Autonomie : Nx` dans le corps de chaque agent, au plus
# égales au plafond ; un agent N1 ne peut pas garder d'outil d'écriture.
AUTONOMIE_MAX = {"parc-maintenance": "N2"}
WRITE_TOOLS = ("Write", "Edit", "NotebookEdit")
AGENT_AUTONOMY_LINE = re.compile(r"^Autonomie\s*:\s*([A-Za-z0-9]+)", re.M)

REQUIRED_SECTIONS = [
    "## Principes non négociables",
    "## Mission",
    "## Déclencheurs",
    "## Méthode",
    "## Format de sortie recommandé",
    "## Checklist qualité avant réponse",
    "## Ressources",
]

ANNEX_FOLDERS = ["references", "templates"]

INPUTS_HEADING = "## Données d’entrée attendues"

RECOMMENDED_FILES = [
    Path("references") / "quality-checklist.md",
    Path("references") / "example-output.md",
    Path("templates") / "prompt-template.md",
]

INDEX_FILES = [
    Path("README.md"),
    Path("docs") / "usage-guide.md",
]

# Un plugin peut avoir un routeur, la skill `<plugin>-router`, dont la table
# d'orientation doit citer toutes les autres skills du plugin.
ROUTER_SUFFIX = "-router"


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str | None]:
    """Retourne les paires clé/valeur du frontmatter YAML simple et une erreur eventuelle."""
    if not text.startswith("---"):
        return {}, "frontmatter YAML absent, le fichier doit commencer par ---"

    lines = text.splitlines()
    closing = None
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            closing = index
            break
    if closing is None:
        return {}, "frontmatter YAML non fermé, délimiteur --- manquant"

    # Un seul niveau d'imbrication suffit : les clés indentées sous `metadata:`
    # sont rangées sous la forme `metadata.version`.
    fields: dict[str, str] = {}
    parent: str | None = None
    for line in lines[1:closing]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if line[0] in " \t" and parent:
            fields[f"{parent}.{key}"] = value
            continue
        parent = key if not value else None
        fields[key] = value
    return fields, None


def raw_description_is_quoted(text: str) -> bool:
    """Indique si la valeur brute de description est entourée de guillemets."""
    for line in text.splitlines():
        if line.startswith("description:"):
            value = line.split(":", 1)[1].strip()
            return len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}
    return False


def check_name_and_description(
    location: str, expected_name: str, kind: str, fields: dict[str, str], text: str, report: Report
) -> str | None:
    """Contrôles communs aux skills et aux agents ; retourne le nom s'il est présent."""
    name = fields.get("name")
    description = fields.get("description")

    if not name:
        report.error(f"{location} : champ name manquant")
    else:
        if name != expected_name:
            report.error(f"{location} : name '{name}' différent du nom de {kind} '{expected_name}'")
        if not NAME_PATTERN.match(name):
            report.error(f"{location} : name '{name}' doit être en kebab-case minuscule")
        if len(name) > NAME_MAX_LENGTH:
            report.error(f"{location} : name de {len(name)} caractères, maximum {NAME_MAX_LENGTH}")

    if not description:
        report.error(f"{location} : champ description manquant")
    else:
        if len(description) < DESCRIPTION_MIN_LENGTH:
            report.warn(
                f"{location} : description de {len(description)} caractères, "
                f"minimum conseillé {DESCRIPTION_MIN_LENGTH}"
            )
        if len(description) > DESCRIPTION_MAX_LENGTH:
            report.error(
                f"{location} : description de {len(description)} caractères, "
                f"maximum {DESCRIPTION_MAX_LENGTH}"
            )
        if " : " in description and not raw_description_is_quoted(text):
            report.error(
                f"{location} : description contenant ' : ' sans guillemets, "
                "YAML invalide, remplacer le deux-points ou entourer la valeur de guillemets"
            )
        if "utiliser quand" not in description.lower():
            report.warn(
                f"{location} : description sans condition de déclenchement, "
                "ajouter une formulation du type 'Utiliser quand ...'"
            )
    return name


def check_em_dash(markdown_file: Path, report: Report) -> None:
    content = markdown_file.read_text(encoding="utf-8")
    for line_number, line in enumerate(content.splitlines(), start=1):
        if EM_DASH in line:
            location = markdown_file.relative_to(ROOT).as_posix()
            report.error(f"{location}:{line_number} : em dash interdit par AGENTS.md")


def check_autonomy(location: str, plugin: str, fields: dict[str, str], report: Report) -> None:
    """`metadata.autonomie` connu, et au plus égal au plafond du plugin s'il en a un."""
    autonomie = fields.get("metadata.autonomie")
    ceiling = AUTONOMIE_MAX.get(plugin)
    if not autonomie:
        if ceiling:
            report.error(
                f"{location} : metadata.autonomie absent, obligatoire dans le plugin {plugin} "
                f"(plafond {ceiling})"
            )
        return
    if autonomie not in AUTONOMIES:
        report.error(f"{location} : metadata.autonomie '{autonomie}' inconnu, attendu {', '.join(AUTONOMIES)}")
    elif ceiling and AUTONOMIES.index(autonomie) > AUTONOMIES.index(ceiling):
        report.error(f"{location} : autonomie {autonomie} au-dessus du plafond {ceiling} du plugin {plugin}")


def tool_list(value: str | None) -> list[str]:
    return [item.strip() for item in (value or "").strip("[]").split(",") if item.strip()]


def agent_can_write(fields: dict[str, str]) -> bool:
    """Un agent sans `tools` hérite de tout, sauf ce que `disallowedTools` retire."""
    disallowed = set(tool_list(fields.get("disallowedTools")))
    allowed = tool_list(fields.get("tools"))
    candidates = [tool for tool in WRITE_TOOLS if not allowed or tool in allowed]
    return any(tool not in disallowed for tool in candidates)


def check_skill(skill_dir: Path, report: Report, plugin: str = "") -> str | None:
    """Valide une skill et retourne son nom si le frontmatter est exploitable."""
    rel = skill_dir.relative_to(ROOT).as_posix()
    skill_file = skill_dir / "SKILL.md"

    if not skill_file.exists():
        report.error(f"{rel} : SKILL.md manquant")
        return None

    text = skill_file.read_text(encoding="utf-8")
    fields, error = parse_frontmatter(text)
    if error:
        report.error(f"{rel}/SKILL.md : {error}")
        return None

    name = check_name_and_description(f"{rel}/SKILL.md", skill_dir.name, "dossier", fields, text, report)

    # claude.ai et l'API Skills refusent toute autre clé de premier niveau ;
    # Claude Code, lui, l'ignorerait sans rien dire.
    for key in fields:
        if "." not in key and key not in PORTABLE_KEYS:
            report.error(
                f"{rel}/SKILL.md : clé '{key}' refusée par claude.ai et l'API Skills, "
                "la ranger sous metadata"
            )

    version = fields.get("metadata.version")
    if not version:
        report.warn(f"{rel}/SKILL.md : metadata.version absent, ajouter version: \"1.0.0\" sous metadata")
    elif not VERSION_PATTERN.match(version):
        report.error(f"{rel}/SKILL.md : metadata.version '{version}' non conforme au format x.y.z")

    updated = fields.get("metadata.updated")
    if not updated:
        report.warn(f"{rel}/SKILL.md : metadata.updated absent, ajouter updated: \"AAAA-MM-JJ\" sous metadata")
    elif not UPDATED_PATTERN.match(updated):
        report.error(f"{rel}/SKILL.md : metadata.updated '{updated}' non conforme au format AAAA-MM-JJ")

    check_autonomy(f"{rel}/SKILL.md", plugin, fields, report)

    for section in REQUIRED_SECTIONS:
        if section not in text:
            report.warn(f"{rel}/SKILL.md : section conseillée absente, {section}")

    for relative_file in RECOMMENDED_FILES:
        if not (skill_dir / relative_file).exists():
            report.warn(f"{rel} : fichier conseillé absent, {relative_file.as_posix()}")

    # Claude ne lit un fichier annexe que si SKILL.md lui dit quand le faire.
    for folder in ANNEX_FOLDERS:
        for annex in sorted(p for p in (skill_dir / folder).glob("*") if p.is_file()):
            relative = annex.relative_to(skill_dir).as_posix()
            if relative not in text:
                report.error(
                    f"{rel}/SKILL.md : {relative} n'est cité nulle part, Claude ne le lira pas ; "
                    "le citer dans la section Ressources en disant quand le lire"
                )

    # Un script que SKILL.md ne cite pas ne sera jamais lancé ; un script sans
    # test n'est pas rejoué par la CI.
    for script in sorted((skill_dir / "scripts").glob("*.py")):
        if script.name.startswith("test_"):
            continue
        relative = script.relative_to(skill_dir).as_posix()
        if relative not in text:
            report.error(f"{rel}/SKILL.md : {relative} n'est cité nulle part, Claude ne le lancera pas")
        if not script.with_name(f"test_{script.name}").exists():
            report.warn(f"{rel} : {relative} sans test_{script.name}, la CI ne le vérifie pas")

    for markdown_file in sorted(skill_dir.rglob("*.md")):
        check_em_dash(markdown_file, report)

    return name


def check_agent(agent_file: Path, report: Report, plugin: str = "") -> str | None:
    """Valide un agent de plugin et retourne son nom si le frontmatter est exploitable."""
    rel = agent_file.relative_to(ROOT).as_posix()
    text = agent_file.read_text(encoding="utf-8")
    fields, error = parse_frontmatter(text)
    if error:
        report.error(f"{rel} : {error}")
        return None

    name = check_name_and_description(rel, agent_file.stem, "fichier", fields, text, report)

    for key in fields:
        if key in PLUGIN_AGENT_UNSUPPORTED_KEYS:
            report.error(f"{rel} : clé '{key}' ignorée par Claude Code pour un agent de plugin")

    ceiling = AUTONOMIE_MAX.get(plugin)
    if ceiling:
        found = AGENT_AUTONOMY_LINE.search(text.split("---", 2)[-1])
        autonomie = found.group(1) if found else ""
        if not autonomie:
            report.error(f"{rel} : ligne « Autonomie : Nx » absente du corps, obligatoire dans le plugin {plugin}")
        elif autonomie not in AUTONOMIES:
            report.error(f"{rel} : autonomie '{autonomie}' inconnue, attendu {', '.join(AUTONOMIES)}")
        elif AUTONOMIES.index(autonomie) > AUTONOMIES.index(ceiling):
            report.error(f"{rel} : autonomie {autonomie} au-dessus du plafond {ceiling} du plugin {plugin}")
        elif autonomie == "N1" and agent_can_write(fields):
            report.error(
                f"{rel} : agent N1, il doit retirer {', '.join(WRITE_TOOLS)} par tools ou disallowedTools"
            )

    body = text.split("---", 2)[-1].strip()
    if not body:
        report.error(f"{rel} : corps vide, l'agent n'a pas de consignes")

    check_em_dash(agent_file, report)
    return name


def read_json(path: Path, report: Report) -> dict | None:
    location = path.relative_to(ROOT).as_posix()
    if not path.exists():
        report.error(f"{location} : fichier absent")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        report.error(f"{location} : JSON invalide, {error}")
        return None


def check_marketplace(plugin_dirs: list[Path], report: Report) -> None:
    """La place de marché, le manifeste de chaque plugin et leur version.

    `claude plugin validate`, en CI, contrôle le schéma complet ; ici, ce qu'il
    ne sait pas : la cohérence entre les fichiers et avec le CHANGELOG.
    """
    marketplace = read_json(MARKETPLACE_FILE, report)
    if marketplace is None:
        return
    entries = marketplace.get("plugins") or []
    if not marketplace.get("owner") or not entries:
        report.error(".claude-plugin/marketplace.json : owner et plugins sont obligatoires")

    listed: set[Path] = set()
    for entry in entries:
        name, source = entry.get("name", ""), entry.get("source", "")
        if name.startswith(RESERVED_PLUGIN_PREFIXES):
            report.error(f"plugin '{name}' : les préfixes claude- et anthropic- sont réservés")
        if not source.startswith("./") or not (ROOT / source).is_dir():
            report.error(f"plugin '{name}' : source '{source}' introuvable dans le dépôt")
            continue
        plugin_dir = (ROOT / source).resolve()
        listed.add(plugin_dir)
        manifest = read_json(plugin_dir / ".claude-plugin" / "plugin.json", report)
        if manifest is None:
            continue
        if manifest.get("name") != name:
            report.error(f"plugin '{name}' : plugin.json porte le nom '{manifest.get('name')}'")

        changelog = plugin_dir / "CHANGELOG.md"
        if not changelog.exists():
            changelog = CHANGELOG_FILE
        changelog_rel = changelog.relative_to(ROOT).as_posix()
        version = manifest.get("version", "")
        releases = RELEASE_HEADING.findall(changelog.read_text(encoding="utf-8"))
        if not VERSION_PATTERN.match(version):
            report.error(f"plugin '{name}' : version '{version}' non conforme au format x.y.z")
        elif not releases or releases[0] != version:
            report.error(
                f"plugin '{name}' : version {version} différente de la dernière version de "
                f"{changelog_rel} ({releases[0] if releases else 'aucune'}) ; les utilisateurs "
                "restent sur la version du manifeste tant qu'elle ne change pas"
            )

    for plugin_dir in plugin_dirs:
        if plugin_dir.resolve() not in listed:
            report.error(
                f"{plugin_dir.relative_to(ROOT).as_posix()} : plugin absent de "
                ".claude-plugin/marketplace.json, personne ne pourra l'installer"
            )


def check_evals(evals_dir: Path, names: list[str], report: Report) -> None:
    """Chaque skill a un cas qui doit la déclencher et un cas voisin qui ne le doit pas.

    `claude plugin eval` les joue ; ici, on vérifie seulement qu'ils existent.
    """
    for name in names:
        for suffix, grader in (("oui", "declenche.md"), ("non", "ne-declenche-pas.md")):
            case = evals_dir / f"{name}-{suffix}"
            location = case.relative_to(ROOT).as_posix()
            if not (case / "prompt.md").exists() or not (case / "graders" / grader).exists():
                report.warn(f"{location} : cas de déclenchement absent, prompt.md et graders/{grader}")


def section_text(text: str, heading: str) -> str | None:
    """Retourne le texte d'une section `## ...`, sans son titre, ou None si elle manque."""
    lines = text.splitlines()
    if heading not in lines:
        return None
    start = lines.index(heading) + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return "\n".join(lines[start:end]).strip()


def check_duplicate_inputs(skill_dirs: list[Path], report: Report) -> None:
    """Deux skills qui demandent exactement les mêmes entrées en ont recopié la liste."""
    by_block: dict[str, list[str]] = {}
    for skill_dir in skill_dirs:
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.exists():
            continue
        block = section_text(skill_file.read_text(encoding="utf-8"), INPUTS_HEADING)
        if block:
            by_block.setdefault(block, []).append(skill_dir.name)
    for names in by_block.values():
        if len(names) > 1:
            report.warn(
                f"section {INPUTS_HEADING[3:]} identique dans {', '.join(names)} : "
                "adapter les entrées à chaque skill"
            )


def check_indexes(names: list[tuple[str, str]], report: Report) -> None:
    """Le README et le guide d'usage citent chaque skill et chaque agent."""
    for index_file in INDEX_FILES:
        path = ROOT / index_file
        if not path.exists():
            report.warn(f"{index_file.as_posix()} : fichier absent, index non vérifié")
            continue
        content = path.read_text(encoding="utf-8")
        for kind, name in names:
            if name not in content:
                report.warn(f"{index_file.as_posix()} : {kind} '{name}' non référencé")


def check_router(plugin_dir: Path, names: list[str], report: Report) -> None:
    """La table d'orientation du routeur, que docs/conventions.md impose de tenir à jour."""
    router_name = plugin_dir.name + ROUTER_SUFFIX
    router = plugin_dir / "skills" / router_name / "SKILL.md"
    if not router.exists():
        return
    content = router.read_text(encoding="utf-8")
    location = router.relative_to(ROOT).as_posix()
    for name in names:
        if name != router_name and f"`{name}`" not in content:
            report.warn(f"{location} : skill '{name}' absente de la table d'orientation")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Valide la structure des plugins.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="traite les avertissements comme des erreurs",
    )
    args = parser.parse_args()

    report = Report()

    plugin_dirs = sorted(
        p for p in PLUGINS_DIR.iterdir() if (p / ".claude-plugin" / "plugin.json").is_file()
    ) if PLUGINS_DIR.is_dir() else []
    if not plugin_dirs:
        print(f"Aucun plugin trouvé dans {PLUGINS_DIR}")
        return 1

    all_skill_dirs: list[Path] = []
    indexed: list[tuple[str, str]] = []
    agent_count = 0

    for plugin_dir in plugin_dirs:
        rel = plugin_dir.relative_to(ROOT).as_posix()
        skills_dir = plugin_dir / "skills"
        agents_dir = plugin_dir / "agents"
        skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
        agent_files = sorted(agents_dir.glob("*.md")) if agents_dir.is_dir() else []
        if not skill_dirs and not agent_files:
            report.error(f"{rel} : ni skill dans skills/, ni agent dans agents/")
            continue

        skill_names: list[str] = []
        for skill_dir in skill_dirs:
            name = check_skill(skill_dir, report, plugin_dir.name)
            if name:
                skill_names.append(name)
        for agent_file in agent_files:
            name = check_agent(agent_file, report, plugin_dir.name)
            if name:
                indexed.append(("agent", name))

        all_skill_dirs.extend(skill_dirs)
        agent_count += len(agent_files)
        indexed.extend(("skill", name) for name in skill_names)
        check_router(plugin_dir, skill_names, report)
        check_evals(plugin_dir / "evals", skill_names, report)

    check_marketplace(plugin_dirs, report)
    check_duplicate_inputs(all_skill_dirs, report)
    check_indexes(indexed, report)

    for warning in report.warnings:
        print(f"WARN  {warning}")
    for error in report.errors:
        print(f"ERROR {error}")

    print(
        f"\n{len(plugin_dirs)} plugins, {len(all_skill_dirs)} skills et {agent_count} agents analysés, "
        f"{len(report.errors)} erreurs, {len(report.warnings)} avertissements"
    )

    if report.errors:
        return 1
    if args.strict and report.warnings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
