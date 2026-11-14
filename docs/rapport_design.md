# Rapport de vérification du design — Phase 19

Date : 13 novembre 2026. Mesures faites en local (serveur de développement, port 8010) avec la sonde
`tools/audit_ui_probe.js`, dans le navigateur intégré, sur une session de test (« audit-ui », sans mot de passe).

## Méthode

- 22 pages : accueil, AI, Software, catalogue produits, Automation, Academy, Solutions, Tarifs, Devis, Blog,
  Documentation, Formations, Tableau de bord, Espace client, Espace étudiant, Projets, Mes cours, Design system,
  Carrières, Sécurité, À propos, Contact.
- 5 largeurs : 375 (téléphone), 768 (tablette), 1024 (petit portable), 1280 (portable), 1536 (grand écran).
- 2 thèmes : sombre (par défaut) et clair.
- Total : **220 mesures** (22 × 5 × 2).
- Règles vérifiées pour chaque mesure : aucun défilement horizontal, contraste du texte ≥ 4,5:1 (≥ 3:1 pour le grand texte),
  zones cliquables ≥ 44 px (règle Apple), un seul `<h1>`, images avec `alt`, champs avec étiquette.
- Contrôle visuel par captures : accueil, Automation et Espace étudiant à 1280 px ; accueil et menu à 375 et 768 px.

## Résultat final

| Règle | Résultat |
|---|---|
| Défilement horizontal | 0 page sur 220 mesures |
| Contraste insuffisant | 0 (thème sombre et thème clair) |
| Cible < 44 px | 0 |
| Nombre de `<h1>` ≠ 1 | 0 |
| Image sans `alt` / champ sans étiquette | 0 / 0 |
| Menu mobile (375, 768, 1024 px) | s'ouvre, occupe tout l'écran, bloque le défilement derrière |
| Menu bureau (1280, 1536 px) | sur une ligne, header de 65 px |

## Problèmes trouvés pendant l'audit et corrigés

| Problème | Cause | Correction |
|---|---|---|
| Pages AI et Software plus larges que l'écran sur téléphone (453 px) | la règle `.hero-visual svg` agrandissait aussi les petites icônes (293 px) | règle limitée au schéma : `.hero-visual > svg` |
| Chiffres collés au texte dans l'espace étudiant (« 0cours suivis ») et règles anciennes ignorées | une accolade `}` manquante dans `app.css` (supprimée avec les dégradés) | accolade remise ; les 3 fichiers CSS sont équilibrés |
| Menu mobile réduit à une ligne (« AI ») | le flou du header (`backdrop-filter`) enfermait le panneau dans les 64 px du header | flou désactivé quand le menu est ouvert |
| Liens trop petits : « En savoir plus » (Solutions), filtres du Blog, liens de la Documentation, « → » de l'espace client, « Parcourez le catalogue » | liens texte de 19 à 26 px de haut | classe `arrow-link` et pastilles à 44 px |
| Case « Gratuits » (Formations) de 18 px | case seule mesurée | toute l'étiquette est cliquable (44 px) ; la sonde mesure désormais l'étiquette |

## Limites (dit honnêtement)

- Pages avec un compte réellement connecté mais sans données (aucun cours, aucune facture) : les cas « liste pleine »
  sont couverts par les tests automatiques, pas par cette mesure visuelle.
- Le bandeau des témoins (cookies) passe au-dessus du menu mobile tant qu'il n'est pas accepté ; il disparaît au premier clic.
- Pas de test sur un vrai iPhone ou Android : l'émulation du navigateur reproduit la largeur, pas le rendu exact de Safari.
