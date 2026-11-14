"""Formation HTML et CSS : les devoirs du projet, corrigés par le professeur.

Fil rouge : l'élève construit pas à pas sa page de présentation (portfolio).
Clés = numéro du chapitre dans la formation (0 = chapitre 1)."""

DEVOIRS = {
    2: ("Devoir 1 : le contenu de votre portfolio",
        "Créez le fichier index.html de votre portfolio, avec une structure complète (doctype, html, head, body).\n\n"
        "Il doit contenir :\n"
        "• un <title> avec votre nom ;\n"
        "• un titre <h1> avec votre nom, et un paragraphe qui vous présente en quelques phrases ;\n"
        "• un titre <h2> « Mes compétences » suivi d'une liste à puces ;\n"
        "• un titre <h2> « Mon parcours » suivi d'une liste numérotée (vos étapes, de la plus ancienne à la plus récente) ;\n"
        "• au moins un mot important en <strong>.\n\n"
        "Rendez votre code HTML complet dans la zone de réponse."),
    4: ("Devoir 2 : liens, images et structure",
        "Améliorez votre portfolio :\n"
        "• organisez la page avec <header> (votre nom et un <nav> avec des liens vers les sections), <main> et <footer> ;\n"
        "• découpez le contenu en <section> avec un id (#apropos, #competences, #projets, #contact), "
        "et faites pointer les liens du menu vers ces ancres ;\n"
        "• ajoutez une photo (ou un avatar) avec un texte alt qui la décrit ;\n"
        "• dans la section Projets, présentez au moins deux projets dans des <article>, avec un titre et une description ;\n"
        "• ajoutez un tableau de vos formations (formation, année, établissement).\n\n"
        "Rendez votre code HTML complet."),
    5: ("Devoir 3 : le formulaire de contact",
        "Ajoutez une section Contact à votre portfolio avec un formulaire complet :\n"
        "• nom (obligatoire), courriel (type email, obligatoire), sujet (liste déroulante d'au moins trois choix) ;\n"
        "• message (textarea, au moins 10 caractères) ;\n"
        "• une case à cocher « J'accepte d'être recontacté » ;\n"
        "• un bouton d'envoi ;\n"
        "• chaque champ a son <label> relié par for et id, et le tout est dans un <fieldset> avec une <legend>.\n\n"
        "Rendez le code HTML de la section."),
    8: ("Devoir 4 : la mise en forme",
        "Créez la feuille de style style.css de votre portfolio et reliez-la à votre page avec <link>.\n\n"
        "Elle doit contenir :\n"
        "• box-sizing: border-box sur tous les éléments ;\n"
        "• une police et un interligne pour toute la page ;\n"
        "• une palette de couleurs cohérente (au moins deux couleurs) ;\n"
        "• un contenu centré avec une largeur maximale (max-width et margin: 0 auto) ;\n"
        "• vos projets présentés en cartes : fond, padding, coins arrondis, ombre ;\n"
        "• un effet :hover sur les liens du menu.\n\n"
        "Rendez le contenu de style.css, et la ligne <link> ajoutée dans le <head>."),
    10: ("Devoir 5 : un portfolio responsive (projet final)",
         "Terminez votre portfolio :\n"
         "• l'en-tête avec Flexbox : votre nom à gauche, le menu à droite ;\n"
         "• les cartes de projets côte à côte (Flexbox ou Grid), qui passent en colonne sur téléphone ;\n"
         "• la balise meta viewport et au moins une media query ;\n"
         "• vos couleurs principales dans des variables CSS (:root) ;\n"
         "• des images qui ne dépassent jamais de leur conteneur.\n\n"
         "Bonus : un mode sombre automatique avec prefers-color-scheme, ou la mise en ligne du site sur GitHub Pages ou "
         "Netlify (donnez l'adresse).\n\n"
         "Rendez votre fichier index.html et votre fichier style.css complets."),
}
