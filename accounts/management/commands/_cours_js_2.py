"""Formation JavaScript pour débutants, chapitres 7 à 11 : les objets, le DOM, les événements, l'asynchrone,
les classes et les modules.

Même structure que le cours de Python (les bases) : Définition, Syntaxe, Exemple 1, Exemple 2 ; puis
« Les exercices sur … » et un exercice de code. Les exercices sur le DOM et les événements sont des pages HTML
avec un script : l'élève voit l'aperçu en direct (pas de résultat attendu). Les autres sont corrigés par console.log."""

MODULES = [
    # ------------------------------------------------------------------ 7. objets
    {
        "titre": "JavaScript 7 · Les objets",
        "lecons": [
            ("texte", "Créer un objet", """Définition :
Un objet regroupe plusieurs informations sur une même chose, sous forme de paires clé : valeur. Chaque paire s'appelle une propriété.

Syntaxe :
```javascript
const nomDeLObjet = {
  cle1: valeur1,
  cle2: valeur2,
};
```
Exemple 1 :
```javascript
const eleve = {
  prenom: "Awa",
  age: 25,
  ville: "Dakar",
  estInscrite: true,
};
```
Exemple 2 : des objets et des tableaux dans un objet
```javascript
const ecole = {
  nom: "Batch Code IA",
  adresse: { ville: "Dakar", pays: "Sénégal" },
  formations: ["HTML", "CSS", "JavaScript"],
};
```"""),
            ("texte", "Lire et modifier les propriétés", """Définition :
On lit une propriété avec un point (notation pointée) ou avec des crochets. On peut ensuite la modifier, en ajouter de nouvelles, ou en supprimer avec delete.

Syntaxe :
```javascript
objet.cle
objet["cle"]
objet.cle = nouvelleValeur;
delete objet.cle;
```
Exemple 1 :
```javascript
const eleve = { prenom: "Awa", age: 25 };
console.log(eleve.prenom);      // Awa
console.log(eleve["age"]);      // 25
console.log(eleve.telephone);   // undefined : la propriété n'existe pas
```
Exemple 2 :
```javascript
const eleve = { prenom: "Awa", age: 25, ville: "Dakar" };
eleve.age = 26;                 // modifier
eleve.email = "awa@exemple.com";  // ajouter
delete eleve.ville;             // supprimer
console.log(eleve);
const cle = "prenom";
console.log(eleve[cle]);        // Awa : les crochets acceptent une variable
```"""),
            ("texte", "Les méthodes et le mot-clé this", """Définition :
Une méthode est une fonction rangée dans un objet. À l'intérieur, this désigne l'objet lui-même.

Syntaxe :
```javascript
const objet = {
  propriete: valeur,
  methode(parametres) {
    instructions avec this.propriete;
  },
};
```
Exemple 1 :
```javascript
const compte = {
  titulaire: "Moussa",
  solde: 5000,
  deposer(montant) {
    this.solde += montant;
  },
};
compte.deposer(2000);
console.log(compte.solde);   // 7000
```
Exemple 2 :
```javascript
const eleve = {
  prenom: "Fatou",
  notes: [14, 16],
  presenter() {
    console.log(`${this.prenom} a ${this.notes.length} notes.`);
  },
};
eleve.presenter();   // Fatou a 2 notes.
```
Attention : n'utilisez pas de fonction fléchée pour une méthode qui a besoin de this."""),
            ("texte", "Parcourir un objet", """Définition :
Object.keys donne la liste des clés, Object.values celle des valeurs, et Object.entries celle des paires [clé, valeur]. La boucle for…in parcourt les clés.

Syntaxe :
```javascript
Object.keys(objet)
Object.values(objet)
Object.entries(objet)
for (const cle in objet) { instructions; }
```
Exemple 1 :
```javascript
const prix = { riz: 650, huile: 1500, sucre: 800 };
console.log(Object.keys(prix));    // ["riz", "huile", "sucre"]
console.log(Object.values(prix));  // [650, 1500, 800]
```
Exemple 2 :
```javascript
const prix = { riz: 650, huile: 1500 };
for (const [produit, montant] of Object.entries(prix)) {
  console.log(`${produit} : ${montant} FCFA`);
}
```"""),
            ("texte", "Les tableaux d'objets", """Définition :
Un tableau d'objets est une liste de choses décrites chacune par un objet : des élèves, des produits, des tâches. C'est la forme la plus courante des données en JavaScript.

Syntaxe :
```javascript
const liste = [
  { cle: valeur },
  { cle: valeur },
];
```
Exemple 1 :
```javascript
const eleves = [
  { nom: "Awa", note: 15 },
  { nom: "Moussa", note: 9 },
  { nom: "Fatou", note: 17 },
];
const admis = eleves.filter((e) => e.note >= 10).map((e) => e.nom);
console.log(admis);   // ["Awa", "Fatou"]
```
Exemple 2 :
```javascript
const meilleur = eleves.reduce((a, b) => (a.note > b.note ? a : b));
console.log(meilleur.nom);   // Fatou
```"""),
            ("texte", "La décomposition et la propagation", """Définition :
La décomposition (destructuring) range des propriétés ou des éléments dans des variables, en une ligne. La propagation (spread, les trois points ...) recopie le contenu d'un objet ou d'un tableau dans un autre.

Syntaxe :
```javascript
const { cle1, cle2 } = objet;
const [premier, deuxieme] = tableau;
const copie = { ...objet };
const tout = [...tableau1, ...tableau2];
```
Exemple 1 :
```javascript
const eleve = { prenom: "Awa", age: 25, ville: "Dakar" };
const { prenom, ville } = eleve;
console.log(prenom, ville);   // Awa Dakar

const [premiere, deuxieme] = ["rouge", "vert", "bleu"];
console.log(premiere);        // rouge
```
Exemple 2 :
```javascript
const base = { prenom: "Awa", ville: "Dakar" };
const copie = { ...base, ville: "Thiès" };   // copie avec la ville modifiée
const a = [1, 2];
const b = [...a, 3, 4];                      // [1, 2, 3, 4]
console.log(Math.max(...b));                 // 4
```"""),
            ("texte", "Le format JSON", """Définition :
JSON est un format de texte qui ressemble aux objets JavaScript. On l'utilise pour échanger des données avec un serveur ou pour les enregistrer. JSON.stringify transforme un objet en texte ; JSON.parse transforme le texte en objet.

Syntaxe :
```javascript
const texte = JSON.stringify(objet);
const objet2 = JSON.parse(texte);
```
Exemple 1 :
```javascript
const eleve = { prenom: "Awa", notes: [12, 15] };
const texte = JSON.stringify(eleve);
console.log(texte);   // {"prenom":"Awa","notes":[12,15]}
```
Exemple 2 :
```javascript
const objet = JSON.parse('{"prenom":"Awa","notes":[12,15]}');
console.log(objet.notes[1]);   // 15
```
En JSON, les clés et les textes sont toujours entre guillemets doubles."""),
            ("texte", "Les exercices sur les objets", """Exo1
Crée un objet livre avec un titre, un auteur et un nombre de pages, puis affiche « titre, de auteur ».

Exo2
Ajoute à l'objet livre une propriété annee, modifie le nombre de pages, puis affiche l'objet.

Exo3
Ajoute à l'objet livre une méthode resume() qui renvoie « titre (pages pages) » en utilisant this.

Exo4
Avec l'objet { riz: 650, huile: 1500, sucre: 800 }, affiche chaque produit et son prix avec Object.entries.

Exo5
Avec un tableau de trois objets { nom, age }, affiche les noms des personnes majeures.

Exo6
Transforme un objet en texte JSON, puis retransforme ce texte en objet et affiche une de ses propriétés."""),
            ("code", "Code : le total d'un panier",
             "Le panier est un tableau d'objets. Complétez :\n"
             "• total : la somme de prix × quantite de chaque produit (avec reduce) ;\n"
             "• noms : les noms des produits séparés par une virgule et un espace (avec map puis join).\n"
             "Le programme doit afficher « Total : 4400 FCFA » puis « Riz, Huile, Sucre ».",
             """\
const panier = [
  { nom: "Riz", prix: 650, quantite: 2 },
  { nom: "Huile", prix: 1500, quantite: 1 },
  { nom: "Sucre", prix: 800, quantite: 2 },
];

const total = 0;   // reduce : somme + prix * quantite
const noms = "";   // map, puis join(", ")

console.log(`Total : ${total} FCFA`);
console.log(noms);
""",
             "Total : 4400 FCFA\nRiz, Huile, Sucre", "javascript"),
        ],
    },
    # ------------------------------------------------------------------ 8. DOM
    {
        "titre": "JavaScript 8 · Le DOM : modifier la page",
        "lecons": [
            ("texte", "Qu'est-ce que le DOM ?", """Définition :
Le DOM (Document Object Model) est la représentation de la page HTML que le navigateur construit en mémoire. Chaque balise devient un objet (un nœud) que JavaScript peut lire et modifier. Quand le DOM change, la page affichée change aussitôt.

L'arbre du DOM
```html
<body>
  <h1>Mes tâches</h1>
  <ul>
    <li>Réviser</li>
    <li>Coder</li>
  </ul>
</body>
```
```tableau
document
 └─ body
     ├─ h1 → "Mes tâches"
     └─ ul
         ├─ li → "Réviser"
         └─ li → "Coder"
```
L'objet document est le point d'entrée : c'est par lui qu'on accède à tous les éléments.

Le script doit s'exécuter quand la page est chargée, sinon il ne trouve pas les éléments : utilisez defer dans le <head>, ou placez la balise <script> juste avant </body>."""),
            ("texte", "Sélectionner un élément", """Définition :
querySelector renvoie le premier élément qui correspond à un sélecteur CSS (ou null s'il n'en trouve aucun). getElementById trouve un élément par son id.

Syntaxe :
```javascript
document.querySelector("selecteur CSS")
document.getElementById("identifiant")
```
Exemple 1 :
```javascript
const titre = document.querySelector("h1");          // le premier h1
const bouton = document.querySelector("#envoyer");   // id="envoyer"
const carte = document.querySelector(".carte");      // class="carte"
```
Exemple 2 :
```javascript
const zone = document.getElementById("resultat");   // sans le #
const lien = document.querySelector("nav a");       // le premier lien du menu
```"""),
            ("texte", "Sélectionner plusieurs éléments", """Définition :
querySelectorAll renvoie la liste de tous les éléments qui correspondent au sélecteur. On la parcourt avec forEach ou for…of.

Syntaxe :
```javascript
const elements = document.querySelectorAll("selecteur CSS");
```
Exemple 1 :
```javascript
const items = document.querySelectorAll("li");
console.log(items.length);   // le nombre de li
```
Exemple 2 :
```javascript
document.querySelectorAll(".prix").forEach((element) => {
  element.textContent += " FCFA";
});
```"""),
            ("texte", "Modifier le texte et le contenu HTML", """Définition :
textContent lit ou remplace le texte d'un élément. innerHTML lit ou remplace son contenu HTML (avec les balises).

Syntaxe :
```javascript
element.textContent = "nouveau texte";
element.innerHTML = "<strong>du HTML</strong>";
```
Exemple 1 :
```javascript
const titre = document.querySelector("h1");
titre.textContent = "Ma nouvelle liste";
```
Exemple 2 :
```javascript
const zone = document.querySelector("#zone");
zone.innerHTML = "<strong>Bravo !</strong> Tâche ajoutée.";
```
Sécurité : n'utilisez jamais innerHTML avec un texte tapé par un utilisateur. S'il contient du HTML ou un script, il serait exécuté. Pour du texte, utilisez toujours textContent."""),
            ("texte", "Modifier les attributs et les champs", """Définition :
On lit et on modifie les attributs d'un élément (src, href, alt…) directement comme des propriétés, ou avec getAttribute et setAttribute. La propriété value donne le contenu d'un champ de formulaire.

Syntaxe :
```javascript
element.attribut = valeur;
element.setAttribute("attribut", valeur);
element.getAttribute("attribut");
champ.value
```
Exemple 1 :
```javascript
const image = document.querySelector("img");
image.src = "images/photo.jpg";
image.alt = "Ma photo";
```
Exemple 2 :
```javascript
const champ = document.querySelector("#prenom");
console.log(champ.value);   // ce que l'utilisateur a tapé
champ.value = "";           // vider le champ
```"""),
            ("texte", "Modifier le style et les classes", """Définition :
La propriété style modifie le CSS d'un élément. classList ajoute, retire ou bascule des classes CSS : c'est la meilleure méthode, car le style reste dans le fichier CSS.

Syntaxe :
```javascript
element.style.propriete = "valeur";
element.classList.add("classe");
element.classList.remove("classe");
element.classList.toggle("classe");
element.classList.contains("classe");
```
Exemple 1 :
```javascript
const titre = document.querySelector("h1");
titre.style.color = "tomato";
titre.style.backgroundColor = "#f0f0f0";   // background-color devient backgroundColor
```
Exemple 2 :
```css
.terminee { text-decoration: line-through; color: gray; }
```
```javascript
const tache = document.querySelector("li");
tache.classList.toggle("terminee");   // ajoute la classe si elle est absente, la retire sinon
console.log(tache.classList.contains("terminee"));
```"""),
            ("texte", "Créer, ajouter et supprimer des éléments", """Définition :
createElement crée un nouvel élément ; append l'ajoute à la fin d'un autre élément (prepend au début) ; remove le supprime de la page.

Syntaxe :
```javascript
const nouveau = document.createElement("balise");
parent.append(nouveau);
element.remove();
```
Exemple 1 :
```javascript
const liste = document.querySelector("#taches");
const item = document.createElement("li");
item.textContent = "Apprendre le DOM";
liste.append(item);
```
Exemple 2 : une liste à partir d'un tableau
```javascript
const fruits = ["mangue", "banane", "papaye"];
const ul = document.querySelector("#fruits");
ul.innerHTML = "";   // vider la liste
fruits.forEach((fruit) => {
  const li = document.createElement("li");
  li.textContent = fruit;
  ul.append(li);
});
```"""),
            ("texte", "Les exercices sur le DOM", """Exo1
Dans une page avec un <h1>, change son texte en « Bienvenue » avec JavaScript.

Exo2
Mets en rouge tous les paragraphes de la page (querySelectorAll et style.color).

Exo3
Ajoute la classe « important » au premier paragraphe, puis vérifie avec classList.contains.

Exo4
Change l'image d'une balise <img> (src) et son texte alternatif (alt).

Exo5
À partir du tableau ["Lundi", "Mardi", "Mercredi"], crée une liste <ul> avec un <li> par jour.

Exo6
Supprime de la page le dernier élément d'une liste."""),
            ("code", "Code : afficher une liste depuis un tableau",
             "Dans le script :\n"
             "• changez le texte du titre h1 en « Mes formations » ;\n"
             "• pour chaque élément du tableau formations, créez un <li> (createElement, textContent) "
             "et ajoutez-le dans la liste #liste ;\n"
             "• écrivez dans le paragraphe #info le nombre de formations, par exemple « 3 formations ».\n"
             "L'aperçu montre le résultat. Quand la page est correcte, marquez la leçon comme terminée.",
             """\
<h1>Titre</h1>
<ul id="liste"></ul>
<p id="info"></p>

<script>
  const formations = ["HTML et CSS", "JavaScript", "Django"];

  // 1. changez le titre

  // 2. créez un <li> par formation

  // 3. le paragraphe #info
</script>
""",
             "", "html"),
        ],
    },
    # ------------------------------------------------------------------ 9. événements
    {
        "titre": "JavaScript 9 · Les événements",
        "lecons": [
            ("texte", "Réagir à un événement : addEventListener", """Définition :
Un événement est quelque chose qui se passe sur la page : un clic, une touche tapée, un formulaire envoyé. addEventListener associe une fonction à un événement : elle s'exécute à chaque fois qu'il se produit.

Syntaxe :
```javascript
element.addEventListener("evenement", fonction);
```
Exemple 1 :
```javascript
const bouton = document.querySelector("#bouton");
bouton.addEventListener("click", () => {
  console.log("Bouton cliqué !");
});
```
Exemple 2 : un compteur
```html
<p>Clics : <span id="compteur">0</span></p>
<button id="bouton">Cliquez-moi</button>
```
```javascript
const affichage = document.querySelector("#compteur");
let clics = 0;
document.querySelector("#bouton").addEventListener("click", () => {
  clics++;
  affichage.textContent = clics;
});
```
On ne met pas de parenthèses après le nom d'une fonction qu'on passe : addEventListener("click", ajouter), et non ajouter(), sinon elle s'exécute tout de suite."""),
            ("texte", "Les principaux événements", """Définition :
Chaque type d'interaction a son événement.
```tableau
Événement    Se produit quand…
click        on clique
dblclick     on double-clique
input        le contenu d'un champ change (à chaque lettre)
change       on valide un changement (liste déroulante, case à cocher)
submit       on envoie un formulaire
keydown      on appuie sur une touche
mouseover    la souris passe sur l'élément
```
Syntaxe :
```javascript
element.addEventListener("input", fonction);
```
Exemple 1 :
```javascript
const choix = document.querySelector("#pays");
choix.addEventListener("change", () => {
  console.log(`Pays choisi : ${choix.value}`);
});
```
Exemple 2 :
```javascript
const carte = document.querySelector(".carte");
carte.addEventListener("mouseover", () => carte.classList.add("survol"));
```"""),
            ("texte", "L'objet événement", """Définition :
La fonction reçoit automatiquement un objet qui décrit l'événement, appelé souvent event. event.target est l'élément concerné ; event.key est la touche appuyée.

Syntaxe :
```javascript
element.addEventListener("evenement", (event) => {
  event.target
  event.key
});
```
Exemple 1 :
```javascript
const champ = document.querySelector("#recherche");
const apercu = document.querySelector("#apercu");
champ.addEventListener("input", (event) => {
  apercu.textContent = event.target.value;
});
```
Exemple 2 :
```javascript
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    console.log("Touche Échap");
  }
});
```"""),
            ("texte", "Les formulaires : submit et preventDefault", """Définition :
Quand on envoie un formulaire, le navigateur recharge la page. event.preventDefault() l'en empêche, pour traiter les données en JavaScript. On écoute l'événement submit du formulaire : il fonctionne aussi avec la touche Entrée.

Syntaxe :
```javascript
formulaire.addEventListener("submit", (event) => {
  event.preventDefault();
  instructions;
});
```
Exemple 1 :
```javascript
const formulaire = document.querySelector("#contact");
formulaire.addEventListener("submit", (event) => {
  event.preventDefault();
  console.log("Formulaire envoyé sans recharger la page.");
  formulaire.reset();   // vide le formulaire
});
```
Exemple 2 : vérifier un champ
```javascript
const champEmail = document.querySelector("#email");
const erreur = document.querySelector("#erreur");
formulaire.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!champEmail.value.includes("@")) {
    erreur.textContent = "Adresse courriel invalide.";
    return;
  }
  erreur.textContent = "";
});
```
La vérification en JavaScript rend le site plus agréable, mais ne protège pas : le serveur (par exemple Django) doit toujours vérifier les données à nouveau."""),
            ("texte", "La délégation d'événements", """Définition :
La délégation consiste à poser un seul écouteur sur un élément parent, puis à regarder avec event.target quel enfant a été cliqué. Elle fonctionne aussi pour les éléments ajoutés plus tard.

Syntaxe :
```javascript
parent.addEventListener("click", (event) => {
  if (event.target.matches("selecteur")) {
    instructions;
  }
});
```
Exemple 1 :
```javascript
const liste = document.querySelector("#taches");
liste.addEventListener("click", (event) => {
  if (event.target.tagName === "LI") {
    event.target.classList.toggle("terminee");
  }
});
```
Exemple 2 :
```javascript
liste.addEventListener("click", (event) => {
  if (event.target.matches(".supprimer")) {
    event.target.closest("li").remove();   // closest remonte jusqu'au li
  }
});
```"""),
            ("texte", "Les exercices sur les événements", """Exo1
Affiche « Bonjour ! » dans un paragraphe quand on clique sur un bouton.

Exo2
Affiche en direct, sous un champ texte, ce que l'utilisateur est en train de taper (événement input).

Exo3
Change la couleur de fond de la page quand on choisit une couleur dans une liste déroulante (événement change).

Exo4
Empêche l'envoi d'un formulaire si le champ « prénom » est vide, et affiche un message d'erreur.

Exo5
Dans une liste, barre un élément quand on clique dessus (classList.toggle), avec un seul écouteur sur la liste.

Exo6
Affiche dans la console le nom de chaque touche appuyée (keydown et event.key)."""),
            ("code", "Code : un compteur avec trois boutons",
             "Complétez le script :\n"
             "• « + 1 » augmente le compteur, « − 1 » le diminue, « Remise à zéro » le remet à 0 ;\n"
             "• le compteur ne descend jamais en dessous de 0 ;\n"
             "• le nombre affiché devient rouge (classe « max ») à partir de 10.\n"
             "Testez dans l'aperçu, puis marquez la leçon comme terminée.",
             """\
<style>
  .max { color: red; font-weight: bold; }
</style>

<p>Compteur : <span id="valeur">0</span></p>
<button id="plus">+ 1</button>
<button id="moins">− 1</button>
<button id="zero">Remise à zéro</button>

<script>
  const affichage = document.querySelector("#valeur");
  let compteur = 0;

  function afficher() {
    affichage.textContent = compteur;
    // ajoutez ou retirez la classe "max" (classList.toggle avec une condition)
  }

  document.querySelector("#plus").addEventListener("click", () => {
    compteur++;
    afficher();
  });

  // les boutons « − 1 » et « Remise à zéro »
</script>
""",
             "", "html"),
        ],
    },
    # ------------------------------------------------------------------ 10. asynchrone
    {
        "titre": "JavaScript 10 · L'asynchrone, les API et le stockage",
        "lecons": [
            ("texte", "Le code asynchrone : setTimeout", """Définition :
Certaines actions prennent du temps : attendre, charger des données sur Internet. JavaScript ne bloque pas la page : il lance l'action, continue le reste du programme, et revient plus tard. C'est le code asynchrone. setTimeout exécute une fonction après un délai, en millisecondes.

Syntaxe :
```javascript
setTimeout(fonction, delaiEnMillisecondes);
```
Exemple 1 :
```javascript
console.log("Début");
setTimeout(() => {
  console.log("Deux secondes plus tard");
}, 2000);
console.log("Fin");
```
Résultat :
```tableau
Début
Fin
Deux secondes plus tard
```
Exemple 2 :
```javascript
setTimeout(() => {
  document.querySelector("#message").remove();
}, 3000);   // le message disparaît après 3 secondes
```"""),
            ("texte", "Répéter : setInterval", """Définition :
setInterval exécute une fonction à intervalle régulier, jusqu'à ce qu'on l'arrête avec clearInterval.

Syntaxe :
```javascript
const minuteur = setInterval(fonction, delaiEnMillisecondes);
clearInterval(minuteur);
```
Exemple 1 :
```javascript
let secondes = 0;
const minuteur = setInterval(() => {
  secondes++;
  console.log(secondes);
  if (secondes === 5) {
    clearInterval(minuteur);
  }
}, 1000);
```
Exemple 2 : une horloge
```javascript
setInterval(() => {
  document.querySelector("#heure").textContent = new Date().toLocaleTimeString("fr-FR");
}, 1000);
```"""),
            ("texte", "Les promesses, async et await", """Définition :
Une promesse (Promise) représente un résultat qui arrivera plus tard. Dans une fonction déclarée async, le mot-clé await attend que la promesse soit tenue : le code se lit alors de haut en bas, comme du code normal.

Syntaxe :
```javascript
async function nomDeLaFonction() {
  const resultat = await promesse;
}
```
Exemple 1 :
```javascript
function attendre(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function demo() {
  console.log("Chargement…");
  await attendre(1000);
  console.log("Terminé après une seconde.");
}

demo();
```
Exemple 2 : l'ancienne écriture, avec then
```javascript
attendre(1000)
  .then(() => console.log("Terminé"))
  .catch((erreur) => console.log(erreur));
```"""),
            ("texte", "Gérer les erreurs : try et catch", """Définition :
try exécute un bloc de code qui peut échouer ; si une erreur se produit, le bloc catch s'exécute au lieu d'arrêter le programme. finally s'exécute dans tous les cas.

Syntaxe :
```javascript
try {
  instructions;
} catch (erreur) {
  instructions;
} finally {
  instructions;
}
```
Exemple 1 :
```javascript
try {
  const objet = JSON.parse("pas du JSON");
} catch (erreur) {
  console.log("Texte JSON invalide.");
}
```
Exemple 2 :
```javascript
async function charger() {
  try {
    const reponse = await fetch("https://exemple.invalide/donnees");
    console.log(reponse.status);
  } catch (erreur) {
    console.log("Impossible de charger :", erreur.message);
  } finally {
    console.log("Chargement terminé.");
  }
}
```"""),
            ("texte", "Récupérer des données : fetch et les API", """Définition :
Une API est une adresse web qui renvoie des données (souvent en JSON) au lieu d'une page. fetch envoie la requête et renvoie une promesse ; reponse.json() transforme la réponse en objets JavaScript.

Syntaxe :
```javascript
const reponse = await fetch(adresse);
const donnees = await reponse.json();
```
Exemple 1 :
```javascript
async function chargerUtilisateurs() {
  try {
    const reponse = await fetch("https://jsonplaceholder.typicode.com/users");
    if (!reponse.ok) {
      throw new Error(`Erreur ${reponse.status}`);
    }
    const utilisateurs = await reponse.json();
    utilisateurs.forEach((u) => console.log(u.name));
  } catch (erreur) {
    console.log("Impossible de charger les données :", erreur.message);
  }
}
chargerUtilisateurs();
```
Exemple 2 : envoyer des données
```javascript
await fetch("/api/messages/", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ texte: "Bonjour" }),
});
```
jsonplaceholder.typicode.com est une API d'exercice gratuite. Dans les exercices du site, le réseau est coupé : testez fetch dans votre propre page."""),
            ("texte", "Enregistrer dans le navigateur : localStorage", """Définition :
localStorage garde des données dans le navigateur du visiteur, même après la fermeture de la page. Il ne garde que du texte : pour un tableau ou un objet, on passe par JSON.

Syntaxe :
```javascript
localStorage.setItem("cle", "valeur");
localStorage.getItem("cle");
localStorage.removeItem("cle");
```
Exemple 1 :
```javascript
localStorage.setItem("theme", "sombre");
console.log(localStorage.getItem("theme"));   // sombre (ou null si absent)
```
Exemple 2 :
```javascript
const taches = [{ texte: "Réviser", terminee: false }];
localStorage.setItem("taches", JSON.stringify(taches));

const sauvegarde = JSON.parse(localStorage.getItem("taches")) || [];
console.log(sauvegarde.length);   // 1
```
Les données restent dans ce navigateur, sur cet ordinateur. N'y mettez jamais de mot de passe ni de donnée sensible."""),
            ("texte", "Les exercices sur l'asynchrone", """Exo1
Affiche « Début », puis « Après 2 secondes » deux secondes plus tard, avec setTimeout.

Exo2
Affiche un compte à rebours de 5 à 0, une valeur par seconde, avec setInterval, puis arrête-le.

Exo3
Écris une fonction attendre(ms) qui renvoie une promesse, et utilise-la avec await pour afficher trois messages espacés d'une seconde.

Exo4
Avec try / catch, affiche « JSON invalide » quand JSON.parse reçoit un texte incorrect.

Exo5
Dans ta propre page, récupère avec fetch la liste https://jsonplaceholder.typicode.com/todos et affiche le titre des 5 premières tâches.

Exo6
Enregistre le prénom tapé dans un champ avec localStorage, et réaffiche-le automatiquement quand on recharge la page."""),
            ("code", "Code : attendre avec await",
             "La fonction charger attend 100 millisecondes, puis affiche « Données reçues ». "
             "Sans await, « Fin » s'affiche trop tôt. Corrigez le programme pour qu'il affiche dans l'ordre :\n"
             "Début\nDonnées reçues\nFin\n"
             "Indice : il suffit d'un seul mot, devant l'appel de charger().",
             """\
function attendre(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function charger() {
  await attendre(100);
  console.log("Données reçues");
}

console.log("Début");
charger();
console.log("Fin");
""",
             "Début\nDonnées reçues\nFin", "javascript"),
        ],
    },
    # ------------------------------------------------------------------ 11. classes et modules
    {
        "titre": "JavaScript 11 · Les classes, les modules et les bonnes pratiques",
        "lecons": [
            ("texte", "Les classes et les objets", """Définition :
Une classe est un modèle pour créer plusieurs objets du même genre. Chaque objet créé à partir d'une classe s'appelle une instance. Le constructor prépare l'objet ; this désigne l'instance en cours.

Syntaxe :
```javascript
class NomDeLaClasse {
  constructor(parametres) {
    this.propriete = valeur;
  }

  methode() {
    instructions;
  }
}

const instance = new NomDeLaClasse(arguments);
```
Exemple 1 :
```javascript
class Eleve {
  constructor(prenom, notes = []) {
    this.prenom = prenom;
    this.notes = notes;
  }

  moyenne() {
    if (this.notes.length === 0) return 0;
    return this.notes.reduce((s, n) => s + n, 0) / this.notes.length;
  }
}

const awa = new Eleve("Awa", [12, 16, 17]);
console.log(awa.moyenne());   // 15
```
Exemple 2 :
```javascript
class Produit {
  constructor(nom, prix) {
    this.nom = nom;
    this.prix = prix;
  }

  prixTTC() {
    return Math.round(this.prix * 1.18);
  }
}

const riz = new Produit("Riz", 650);
console.log(`${riz.nom} : ${riz.prixTTC()} FCFA`);
```"""),
            ("texte", "L'héritage : extends et super", """Définition :
L'héritage crée une classe à partir d'une autre : la classe enfant (extends) reçoit toutes les propriétés et méthodes de la classe parent, et peut en ajouter. super appelle le constructor du parent.

Syntaxe :
```javascript
class Enfant extends Parent {
  constructor(parametres) {
    super(parametresDuParent);
    this.nouvellePropriete = valeur;
  }
}
```
Exemple 1 :
```javascript
class Animal {
  constructor(nom) {
    this.nom = nom;
  }
  parler() {
    return `${this.nom} fait un bruit.`;
  }
}

class Chien extends Animal {
  parler() {
    return `${this.nom} aboie.`;
  }
}

console.log(new Chien("Rex").parler());   // Rex aboie.
```
Exemple 2 :
```javascript
class Delegue extends Eleve {
  constructor(prenom, classe) {
    super(prenom);
    this.classe = classe;
  }
  presenter() {
    return `${this.prenom}, délégué de la ${this.classe}`;
  }
}

const moussa = new Delegue("Moussa", "terminale");
console.log(moussa.presenter());
console.log(moussa.moyenne());   // 0 : méthode héritée de Eleve
```"""),
            ("texte", "Lancer une erreur : throw", """Définition :
throw lance une erreur quand une situation est impossible. L'erreur arrête la fonction ; on l'attrape avec try / catch.

Syntaxe :
```javascript
throw new Error("message");
```
Exemple 1 :
```javascript
function retirer(solde, montant) {
  if (montant > solde) {
    throw new Error("Solde insuffisant.");
  }
  return solde - montant;
}

try {
  retirer(1000, 5000);
} catch (erreur) {
  console.log(erreur.message);   // Solde insuffisant.
}
```
Exemple 2 :
```javascript
function diviser(a, b) {
  if (b === 0) {
    throw new Error("Division par zéro impossible.");
  }
  return a / b;
}
```

Les erreurs les plus fréquentes dans la console
```tableau
Erreur            Cause habituelle
ReferenceError    une variable mal écrite, ou utilisée avant d'être déclarée
TypeError         utiliser une valeur de façon impossible (null.textContent :
                  l'élément n'a pas été trouvé par querySelector)
SyntaxError       une parenthèse, une accolade ou un guillemet oublié
```"""),
            ("texte", "Les modules : import et export", """Définition :
Un module est un fichier JavaScript qui partage certaines de ses fonctions avec d'autres fichiers. export rend une fonction disponible ; import la récupère dans un autre fichier. On découpe ainsi un gros programme en petits fichiers clairs.

Syntaxe :
```javascript
export function nom() { }
import { nom } from "./fichier.js";
```
```html
<script type="module" src="main.js"></script>
```
Exemple 1 : le fichier outils.js
```javascript
export function formaterPrix(montant) {
  return `${montant.toLocaleString("fr-FR")} FCFA`;
}

export const TVA = 0.18;
```
Exemple 2 : le fichier main.js
```javascript
import { formaterPrix, TVA } from "./outils.js";

console.log(formaterPrix(1500 * (1 + TVA)));
```
Les modules ne fonctionnent pas en ouvrant le fichier HTML par un double-clic : il faut un petit serveur local, par exemple l'extension « Live Server » de Visual Studio Code."""),
            ("texte", "Déboguer et bonnes pratiques", """Définition :
Déboguer, c'est trouver et corriger les erreurs d'un programme. Les bonnes pratiques sont des habitudes qui rendent le code plus clair et évitent les erreurs.

Les outils pour déboguer
• console.log : afficher une valeur pour vérifier ce qu'elle contient ;
• console.table(tableau) : afficher un tableau d'objets sous forme de tableau ;
• l'instruction debugger; met le programme en pause à cette ligne quand les outils de développement (F12) sont ouverts ;
• l'onglet « Réseau » (Network) montre les requêtes fetch et leurs réponses.

Exemple :
```javascript
const eleves = [{ nom: "Awa", note: 15 }, { nom: "Moussa", note: 9 }];
console.table(eleves);
```

Les bonnes pratiques
• const par défaut, let si la valeur change, jamais var ;
• toujours === et !== ;
• des noms clairs : calculerTotal, listeTaches, estConnecte ;
• des fonctions courtes, qui font une seule chose ;
• textContent plutôt qu'innerHTML pour du texte venant de l'utilisateur ;
• le style dans le CSS : JavaScript ajoute ou retire des classes ;
• un code indenté, et des commentaires qui expliquent pourquoi.

Et ensuite ?
Un framework d'interface (React, Vue, Svelte), TypeScript, Node.js pour les serveurs, ou Django (formation du site) pour la partie serveur en Python."""),
            ("texte", "Les exercices sur les classes et les modules", """Exo1
Crée une classe Rectangle avec une largeur et une hauteur, et une méthode aire().

Exo2
Crée trois rectangles différents et affiche l'aire de chacun.

Exo3
Crée une classe Carre qui hérite de Rectangle : son constructor reçoit un seul côté et appelle super(cote, cote).

Exo4
Ajoute à la classe Rectangle une vérification : si la largeur ou la hauteur est négative, lance une erreur avec throw.

Exo5
Attrape cette erreur avec try / catch et affiche son message.

Exo6
Range la classe Rectangle dans un fichier formes.js, exporte-la, et importe-la dans main.js."""),
            ("code", "Code : une classe CompteBancaire",
             "Complétez la classe CompteBancaire :\n"
             "• deposer(montant) ajoute le montant au solde ;\n"
             "• retirer(montant) lance une erreur « Solde insuffisant. » (throw new Error) si le montant dépasse le solde, "
             "sinon le retire ;\n"
             "• le programme attrape l'erreur avec try / catch et affiche son message.",
             """\
class CompteBancaire {
  constructor(titulaire, solde = 0) {
    this.titulaire = titulaire;
    this.solde = solde;
  }

  deposer(montant) {
    // ajoutez le montant au solde
  }

  retirer(montant) {
    // lancez une erreur si le montant dépasse le solde, sinon retirez-le
  }
}

const compte = new CompteBancaire("Awa", 1000);
compte.deposer(500);
console.log(compte.solde);

try {
  compte.retirer(5000);
} catch (erreur) {
  console.log(erreur.message);
}

compte.retirer(300);
console.log(compte.solde);
""",
             "1500\nSolde insuffisant.\n1200", "javascript"),
        ],
    },
]
