# Design system de BATCH CODE IA

> Défini avant l'implémentation, d'après [CAHIER_DESIGN.md](CAHIER_DESIGN.md). HubSpot, Red Hat, GitHub et Microsoft ont
> servi de références de **niveau professionnel et de structure** seulement : aucune couleur, police, logo, texte ou
> composant n'est repris.

## 1. Principes

| Principe | En pratique |
|---|---|
| Sobre et premium | Fond très sombre et neutre, beaucoup d'espace, peu d'éléments par écran |
| Une seule couleur d'accent | Le « bleu Batch » sert aux actions principales et aux liens ; rien d'autre n'est coloré |
| Les divisions se distinguent par leurs **icônes**, pas par des couleurs | Une icône au trait par division, même style partout |
| Aucun effet décoratif permanent | Plus de code qui défile, de halos, de néons ni de dégradés de fond |
| Lisible d'abord | Contraste AA partout (calculé), corps 16 px, zones tactiles de 44 px minimum |

## 2. Palette (variables CSS, `static/css/tokens.css`)

| Variable | Sombre (défaut) | Clair | Usage | Contraste du texte |
|---|---|---|---|---|
| `--background` | `#0A0C10` | `#FFFFFF` | fond des pages | — |
| `--foreground` | `#ECEEF2` | `#0E1116` | texte principal | 16,9 / 18,9 |
| `--card` | `#12151B` | `#FFFFFF` | cartes, panneaux | — |
| `--secondary` | `#191D25` | `#F4F6F9` | surfaces secondaires, boutons secondaires | — |
| `--muted` | `#959DAD` | `#566070` | texte secondaire | 7,2 / 6,4 |
| `--border` | `#262B35` | `#E2E5EB` | bordures fines (1 px) | — |
| `--primary` | `#2F5BEA` | `#2F5BEA` | **bleu Batch** : boutons principaux | blanc sur bleu : 5,5 |
| `--primary-hover` | `#2649C8` | `#2649C8` | survol | — |
| `--accent` | `#7C9DFF` | `#2F5BEA` | liens, focus, petits repères | 7,6 / 5,5 |
| `--success` / `--warning` / `--danger` | `#3CCB7F` / `#E9B949` / `#F07167` | assombris en clair | **états seulement** (pas de décoration) | ≥ 4,5 |

Le mode sombre est le défaut (choix du brief) ; le bouton soleil/lune du menu bascule en clair, et le choix est retenu.

**Exceptions écrites** (seules couleurs hors jetons) : l'éditeur de code `.codelab` et les blocs de code des leçons
(`.lecon-code`, `.lecon-syntaxe`, coloration Pygments dans `static/css/lecon.css`), volontairement sombres dans les deux
thèmes ; le cadre sombre d'une leçon reprend les valeurs exactes du thème sombre ; les attributs HTML qui ne lisent pas
les variables CSS (`theme-color`, `accent-color` du lecteur vidéo) et la page Revenus de l'administration Django utilisent
`#2F5BEA` en dur.

## 3. Typographie

Une seule famille : **Inter** (hébergée sur le site, pas de service externe), avec les polices système en repli.

| Niveau | Taille | Poids | Usage |
|---|---|---|---|
| H1 | `clamp(2.5rem, 6vw, 4.25rem)` | 600, interlettrage −0,035 em | une phrase courte par page |
| H2 | `clamp(1.75rem, 3.4vw, 2.5rem)` | 600 | titres de section |
| H3 | `1.25rem` | 600 | titres de carte |
| Corps | `1rem` / 1,6 | 400 | texte |
| Petit | `0.875rem` | 500 | métadonnées, étiquettes |
| Surtitre | `0.75rem`, majuscules, interlettrage 0,12 em | 600 | « AI • SOFTWARE • AUTOMATION • EDUCATION » |

## 4. Formes, espaces, mouvement

- Échelle d'espacement de 4 px (`--space-1` … `--space-9`, jusqu'à 96 px entre sections).
- Rayons : 6 px (étiquettes), 8 px (boutons, champs), 12 px (cartes), 16 px (grands panneaux).
- Bordures : 1 px `--border` ; au survol d'une carte : bordure plus claire, élévation de 2 px, ombre douce.
- Mouvement : 150 ms (couleurs), 200–250 ms (élévation, ouverture des menus), courbe `cubic-bezier(.2,.7,.2,1)` ;
  apparition des sections en fondu léger une seule fois ; **aucune animation permanente** ; tout est coupé si le
  système demande de réduire les animations.

## 5. Composants (un seul exemplaire de chacun)

| Composant | Fichier | Remarque |
|---|---|---|
| Button | `.btn` (primary, secondary, ghost, danger ; small, large, block) | 44 px de haut minimum |
| Card | `.card`, `.card-link` | bordure fine, survol subtil |
| Badge | `.badge`, `.pill` (neutral, success, warning, danger, info) | |
| Input, Select | styles des champs de formulaire | focus visible bleu |
| Modal | `<dialog class="modal">` | |
| Dropdown / mega-menu | `templates/components/navbar.html` | `<details>` accessible au clavier |
| Navbar | `templates/components/navbar.html` | |
| Sidebar | `templates/components/sidebar.html` | espaces client et étudiant |
| Footer | `templates/components/footer.html` | |
| Tabs, Accordion | `.tabs` (JS minimal), `<details class="accordion">` | |
| Toast, Alert | `.toast`, `.alert` | |
| Table, Pagination | `.table-wrap table`, `templates/components/pagination.html` | tableau lisible sur téléphone |
| PricingCard | `templates/billing/_plan_card.html`, `templates/solutions/_package_card.html` | |
| ProductCard | `templates/components/product_card.html` | |
| CourseCard | `templates/components/course_card.html` | |
| AgentCard | `templates/components/agent_card.html` | |
| WorkflowCard | `templates/components/workflow_card.html` | schéma déclencheur → … → résultat |
| DivisionCard | `templates/components/division_card.html` | |
| Icônes | `templates/components/icon.html` | icônes au trait (SVG), 24 px, `currentColor` |

Tous les composants sont montrés sur `/design-system/`.

## 6. Navigation

```
[Logo]  AI ▾  Software ▾  Automation ▾  Academy ▾  Solutions  Tarifs        Documentation  Se connecter  [Commencer]
         │
         └ mega-menu : 3–4 entrées, chacune avec une ligne d'explication
           AI → Agents · Copilotes · Solutions IA · Plateforme
           Software → SaaS · Applications · Outils pour développeurs · Tous les produits
           Automation → Workflows · Intégrations · Automatisation IA
           Academy → Formations · Parcours · Certificats · Sessions
```

Sur téléphone : bouton « Menu » (44 px) qui ouvre un panneau plein écran ; les sous-menus s'ouvrent en accordéon.
Connecté : « Commencer » devient « Tableau de bord », et un menu compte remplace « Se connecter ».

## 7. Mises en page

| Gabarit | Structure |
|---|---|
| Marketing (accueil, divisions, tarifs) | En-tête fixe ; sections pleine largeur, contenu limité à 1200 px ; une idée par section |
| Division | Héros (surtitre, H1, sous-titre, 2 boutons, visuel au trait) → offre → cartes → appel à l'action |
| Catalogue | Filtres en ligne → grille de cartes → pagination |
| Application (tableaux de bord, espace étudiant) | Barre latérale à gauche (248 px), en-tête de page, contenu au centre ; sur téléphone la barre devient une rangée défilante |

## 8. Points de contrôle (mesurés par l'agent `audit-ui`)

Contraste ≥ 4,5:1 pour le texte · zones cliquables ≥ 44 px · aucun débordement horizontal à 375, 768, 1024, 1280 et
1536 px · focus visible · chaque image a un texte alternatif · chaque champ a une étiquette · une seule balise `<h1>` par page.
