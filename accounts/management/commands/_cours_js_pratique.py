"""Formation JavaScript : les devoirs du projet (corrigés par le professeur) et les solutions des exercices (pour les tests).

Fil rouge : une application « liste de tâches » (to-do list), construite pas à pas.
Clés de DEVOIRS = numéro du chapitre dans la formation (0 = chapitre 1). SOLUTIONS sert aux tests, pas aux élèves."""

PROJET = ("Projet fil rouge : une application « Ma liste de tâches ». Chaque devoir ajoute une étape au même projet.\n\n")

DEVOIRS = {
    4: ("Devoir 1 : la calculatrice de notes",
        "Avant de construire la liste de tâches, entraînez-vous avec les fonctions. Écrivez un fichier notes.js avec :\n"
        "1. une fonction moyenne(notes) qui renvoie la moyenne d'un tableau de notes (0 si le tableau est vide) ;\n"
        "2. une fonction mention(moyenne) qui renvoie « Très bien », « Bien », « Assez bien », « Passable » ou « Insuffisant » ;\n"
        "3. une fonction fléchée arrondir(n) qui arrondit à deux chiffres après la virgule ;\n"
        "4. un programme qui affiche, pour trois élèves de votre choix, leur moyenne arrondie et leur mention.\n\n"
        "À rendre : le code complet et ce qu'il affiche dans la console."),
    6: ("Devoir 2 : la logique de la liste de tâches", PROJET +
        "En JavaScript seul (sans page HTML), représentez la liste de tâches :\n"
        "1. un tableau taches d'objets { id, texte, terminee } ;\n"
        "2. une fonction ajouter(texte) qui ajoute une tâche non terminée avec un id unique ;\n"
        "3. une fonction basculer(id) qui inverse terminee ;\n"
        "4. une fonction supprimer(id) (avec filter) ;\n"
        "5. une fonction resume() qui renvoie « 2 tâches sur 5 terminées ».\n"
        "Testez chaque fonction avec console.log.\n\n"
        "À rendre : le code et le résultat affiché dans la console."),
    8: ("Devoir 3 : l'interface de la liste de tâches", PROJET +
        "Créez index.html, style.css et script.js :\n"
        "1. un formulaire (un champ et un bouton « Ajouter ») et une liste <ul> ;\n"
        "2. à l'envoi du formulaire (submit, preventDefault), la tâche est ajoutée au tableau, puis la liste est réaffichée "
        "(une fonction afficher() qui vide la liste et recrée un <li> par tâche, avec textContent) ;\n"
        "3. un clic sur une tâche la marque comme terminée (classe CSS « terminee ») ;\n"
        "4. un bouton ✕ supprime la tâche (délégation d'événements sur la liste) ;\n"
        "5. on ne peut pas ajouter une tâche vide.\n\n"
        "À rendre : les trois fichiers (ou le lien d'un dépôt GitHub)."),
    9: ("Devoir 4 : enregistrer les tâches", PROJET +
        "1. Enregistrez le tableau des tâches dans localStorage (JSON.stringify) après chaque modification.\n"
        "2. Au chargement de la page, rechargez les tâches enregistrées (JSON.parse, avec un tableau vide par défaut).\n"
        "3. Ajoutez un bouton « Idées de tâches » qui récupère avec fetch 5 tâches sur "
        "https://jsonplaceholder.typicode.com/todos?_limit=5 et les ajoute à la liste. "
        "Gérez l'erreur avec try / catch : un message s'affiche si le chargement échoue.\n\n"
        "À rendre : le fichier script.js complet, et une phrase qui explique pourquoi il faut JSON.stringify."),
    10: ("Devoir final : la liste de tâches complète", PROJET +
         "Terminez l'application :\n"
         "1. organisez le code avec une classe ListeTaches (méthodes ajouter, basculer, supprimer, enregistrer) ;\n"
         "2. ajoutez trois filtres : Toutes, À faire, Terminées ;\n"
         "3. affichez un compteur « 3 tâches restantes » ;\n"
         "4. ajoutez un bouton « Supprimer les tâches terminées » ;\n"
         "5. publiez le projet sur GitHub, et mettez-le en ligne gratuitement avec GitHub Pages.\n\n"
         "À rendre : l'adresse du site en ligne et le lien du dépôt GitHub."),
}

SOLUTIONS = {
    "Code : votre premier programme":
        'console.log("Bonjour, JavaScript !");\nconsole.log("J\'apprends à coder.");\nconsole.log(2000 + 26);\n',
    "Code : se présenter avec un gabarit":
        'const prenom = "Awa";\nconst age = 25;\n'
        'console.log(`Je m\'appelle ${prenom} et j\'ai ${age} ans.`);\n'
        'console.log(`L\'an prochain, j\'aurai ${age + 1} ans.`);\n',
    "Code : la mention d'une note":
        'function mention(note) {\n  if (note >= 16) return "Très bien";\n  else if (note >= 14) return "Bien";\n'
        '  else if (note >= 12) return "Assez bien";\n  else if (note >= 10) return "Passable";\n  else return "Insuffisant";\n}\n'
        'console.log(mention(17));\nconsole.log(mention(12.5));\nconsole.log(mention(8));\n',
    "Code : table de multiplication et somme":
        'for (let i = 1; i <= 5; i++) {\n  console.log(`7 x ${i} = ${7 * i}`);\n}\n'
        'let somme = 0;\nfor (let i = 1; i <= 100; i++) {\n  somme += i;\n}\nconsole.log(`Somme : ${somme}`);\n',
    "Code : trois fonctions fléchées":
        'const carre = (n) => n * n;\nconst estPair = (n) => n % 2 === 0;\n'
        'const prixTTC = (prix, taux = 0.18) => Math.round(prix * (1 + taux));\n'
        'console.log(carre(5));\nconsole.log(estPair(7));\nconsole.log(estPair(10));\nconsole.log(prixTTC(1000));\n',
    "Code : statistiques des notes":
        'const notes = [12, 8, 15, 19, 10];\n'
        'const moyenne = notes.reduce((somme, n) => somme + n, 0) / notes.length;\n'
        'const admis = notes.filter((n) => n >= 10);\n'
        'console.log(moyenne);\nconsole.log(admis);\nconsole.log(Math.max(...notes));\n',
    "Code : le total d'un panier":
        'const panier = [\n  { nom: "Riz", prix: 650, quantite: 2 },\n  { nom: "Huile", prix: 1500, quantite: 1 },\n'
        '  { nom: "Sucre", prix: 800, quantite: 2 },\n];\n'
        'const total = panier.reduce((somme, p) => somme + p.prix * p.quantite, 0);\n'
        'const noms = panier.map((p) => p.nom).join(", ");\n'
        'console.log(`Total : ${total} FCFA`);\nconsole.log(noms);\n',
    "Code : attendre avec await":
        'function attendre(ms) {\n  return new Promise((resolve) => setTimeout(resolve, ms));\n}\n'
        'async function charger() {\n  await attendre(100);\n  console.log("Données reçues");\n}\n'
        'console.log("Début");\nawait charger();\nconsole.log("Fin");\n',
    "Code : une classe CompteBancaire":
        'class CompteBancaire {\n  constructor(titulaire, solde = 0) {\n    this.titulaire = titulaire;\n    this.solde = solde;\n  }\n'
        '  deposer(montant) {\n    this.solde += montant;\n  }\n'
        '  retirer(montant) {\n    if (montant > this.solde) {\n      throw new Error("Solde insuffisant.");\n    }\n'
        '    this.solde -= montant;\n  }\n}\n'
        'const compte = new CompteBancaire("Awa", 1000);\ncompte.deposer(500);\nconsole.log(compte.solde);\n'
        'try {\n  compte.retirer(5000);\n} catch (erreur) {\n  console.log(erreur.message);\n}\n'
        'compte.retirer(300);\nconsole.log(compte.solde);\n',
}
