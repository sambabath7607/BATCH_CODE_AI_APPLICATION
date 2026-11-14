# Batch Academy — formations

> Section 10 du cahier des charges. Code : `courses/` (contenu), `learning/` (apprentissage), `marketplace/` (achat),
> `academy/` (pages de la division et espace étudiant), `cohortes/` (sessions avec formateur).

## Structure

```
Academy
├── Course (catégorie, niveau, prix, gratuit ou payant, inclus ou non dans un abonnement)
│   └── Module (obligatoire ou facultatif)
│       └── Lesson : texte, vidéo (fichier, YouTube/Vimeo ou Mux), PDF, quiz, exercice de code, devoir ; ressources jointes
├── Student → Enrollment (inscription) → LessonProgress (progression), QuizAttempt, Submission (devoirs)
├── Certificate : code unique sur l'inscription, page publique de vérification et PDF
└── LearningPath (parcours : suite de cours, prix de lot)
```

## Pistes (image du cahier des charges)

Programming, Python, Django, AI, DevOps, Automation : `academy/services.py` (`TRACKS`). Un cours entre dans une piste par sa
catégorie ou un mot-clé de son titre ; page d'une piste : `/academy/courses/?piste=python`.

## Adresses

| Page | Adresse |
|---|---|
| Accueil de la division | `/academy/` |
| Catalogue, fiche d'un cours, parcours | `/academy/courses/`, `/academy/courses/<cours>/`, `/academy/learning-paths/` → redirections 301 vers `/formations/`, `/cours/<cours>/`, `/parcours/` (adresses canoniques déjà référencées) |
| Professeurs | `/academy/instructors/` |
| Espace étudiant | `/academy/dashboard/`, `/academy/my-courses/`, `/academy/progress/`, `/academy/certificates/` |

## Accès et ventes

Achat à l'unité (avec professeur choisi et commission), mensualités, cadeaux, licences d'équipe, abonnement « Notions de base »,
**Academy tout inclus** (tous les cours publiés, `billing.SubscriptionPlan.grants_academy`), sessions à places limitées.
À la fin d'un abonnement, l'accès expire mais la progression est conservée.
