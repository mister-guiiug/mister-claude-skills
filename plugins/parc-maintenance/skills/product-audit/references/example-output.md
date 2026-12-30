# Exemple de sortie, fictif

Exemple fictif : les produits, fichiers, mesures et constats sont inventés pour montrer le niveau de détail attendu.

---

## C1. Rendre ses données à l’utilisateur quand il change de téléphone

**Problème.** `miss-exemple` garde six mois de suivi dans le navigateur, sans sauvegarde. Changer de téléphone ou vider le navigateur efface tout, sans avertissement.
**Preuve.** Observé : `miss-exemple/src/store/journal.ts:41` n’écrit que dans `localStorage` ; aucun export dans les réglages, sur téléphone comme sur ordinateur. Supposé : la fréquence des pertes, rien ne la mesure.
**Bénéfice.** L’utilisateur peut se fier à l’application dans la durée.
**Solution.** Export et import d’un fichier depuis les réglages, et un rappel après trente jours sans sauvegarde. Écarté : la synchronisation par compte, qui ferait perdre la promesse « sans inscription ».
**Où.** `miss-exemple` ; `mister-demo` a déjà un export semblable (`src/lib/export.ts`), donc candidat au socle.
**Effort** : M. **Risque** : un import qui écrase des données plus récentes. **Dépend de** : rien.
**Réussi quand** un export fait sur un appareil redonne le même journal sur un autre, et qu’un fichier abîmé est refusé sans toucher aux données présentes.
**À confier à** `promotion-scout` pour la partie socle, puis une session de développement.

---

## Fiche : `mister-demo`

- **Pour** : les bénévoles qui tiennent la caisse d’une fête.
- **Promesse** : encaisser sans connexion.
- **Verdict** : proche.
- **Ce qui manque** : l’écran d’accueil montre des réglages avant la caisse (C4) ; aucun contact en cas de problème (C6, axe non demandé).
- **À préserver** : la saisie en deux gestes, plus rapide que les produits comparés.
- **Lecture** : approfondie, essayée en ligne en 375 px et sur ordinateur. Impression du ticket non essayée, voir `NON-VERIFIE.md`.
