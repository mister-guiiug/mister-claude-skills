# Exemple de sortie, fictif

Exemple fictif : les dépôts, les PR et les mesures sont inventés.

---

## Arrêt, vague 1

31 PR ouvertes : 26 prêtes, 3 rouges, 1 rupture, 1 hors tour.

| PR | Cause | Correction | CI |
| --- | --- | --- | --- |
| miss-demo#41 | Budget : 312,4 kB pour 310 | Borne à 317, mesure et écart dans `_pourquoi` | verte |
| mister-exemple#18 | `npm audit`, rouge aussi sur `main` | PR de réparation mister-exemple#19 | verte sur #19 |
| miss-autre#7 | Test qui supposait l’absence de `matchMedia` | Test adapté à jsdom 32 | en cours |

**À toi**

1. Fusionner la vague 1, 24 PR sur 14 dépôts. Les applications concernées seront redéployées :

   ```powershell
   python "<skill>/scripts/tour.py" fusionner "<dossier du tour>" 1
   ```

2. Arbitrer miss-demo#42, exemple-lib 3 vers 4. Je recommande de l’accepter : la seule rupture concerne une option que le dépôt n’utilise pas.

---

## Bilan du tour

31 PR ouvertes au départ, 0 à la fin : 29 fusionnées en 3 vagues, 1 fermée par Renovate, 1 laissée hors tour. 14 dépôts sur 14 sont verts sur `main`, déploiements compris.
