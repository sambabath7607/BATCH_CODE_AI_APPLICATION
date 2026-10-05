# Batch Code IA : application mobile

Application Expo / React Native (TypeScript, interface en français, thème bleu marine). Elle sert à **suivre ses formations** : mes cours, plan du cours, leçons (texte, vidéo, PDF, quiz, code en lecture, devoirs à remettre), catalogue avec recherche, profil.

**L'achat se fait sur le site web.** L'application ne contient aucun lien ni bouton d'achat : c'est une condition de l'App Store et de Google Play pour les contenus vendus ailleurs.

## Lancer en développement
```bash
cd mobile
npm install
# adresse de votre serveur Django : app.json → expo.extra.apiUrl (ou « Options avancées » sur l'écran de connexion)
npx expo start          # puis scanner le code avec l'application Expo Go
npm run typecheck       # vérification TypeScript
```
Sur un téléphone, `localhost` désigne le téléphone : utilisez l'adresse IP de votre ordinateur (ex. `http://192.168.1.20:8000`) et ajoutez-la à `DJANGO_ALLOWED_HOSTS`.

## Connexion et sécurité
- `POST /api/auth/login/` renvoie un **jeton personnel**, stocké dans le trousseau du téléphone (Keychain / Keystore via `expo-secure-store`). Le serveur ne garde que son empreinte (SHA-256) ; « Se déconnecter » le révoque.
- La double authentification (TOTP) est gérée : le serveur répond `two_factor_required`, l'application demande le code.
- Le blocage après essais ratés s'applique aussi à l'application.

## Publier sur les magasins
1. Mettez l'adresse de production (HTTPS) dans `app.json` → `expo.extra.apiUrl`.
2. Identifiants `com.batchcodeia.app` à adapter si besoin. Remplacez les icônes dans `assets/`.
3. `npm install -g eas-cli`, `eas login`, `eas build --platform all`, puis `eas submit`.
4. Il faut **vos propres comptes** développeur Apple (99 $ US/an) et Google Play (25 $ US une fois), une politique de confidentialité en ligne, et la revue des magasins (quelques jours).

## Notifications, hors ligne, messages, séances
- **Push** : `expo-notifications`. Renseignez `expo.extra.eas.projectId` dans `app.json` (compte Expo/EAS) ; côté serveur `PUSH_ENABLED=1`. Un appui sur la notification ouvre l'écran concerné.
- **Hors ligne** : les réponses de l'API déjà vues sont gardées en cache ; le bouton « Télécharger » d'un cours garde ses leçons accessibles. Les leçons terminées hors ligne sont envoyées au retour du réseau. Le cache est vidé à la déconnexion (file d'envoi comprise). Voir « Langue » et « Quiz et devoirs hors ligne » ci-dessous.
- **Messages** et **Séances** : onglets dédiés (écrire au professeur, réserver une séance, la rejoindre).

## Langue (français / English)
- `src/i18n.tsx` : dictionnaire `{fr, en}`, `t(clé, params)`, `I18nProvider` et `useI18n()`. Le français est la référence ; une clé ajoutée en français doit l'être en anglais (TypeScript le vérifie).
- Langue choisie : réglage enregistré (clé `lang`, AsyncStorage) sinon langue de l'appareil (`fr…` → français, autre → anglais, inconnue → français). Le choix se fait sur l'écran Profil (et sur l'écran de connexion).
- Chaque requête à l'API envoie l'en-tête `Accept-Language` (le serveur traduit ses messages), y compris l'enregistrement du jeton push.

## Quiz et devoirs hors ligne
- « Télécharger pour le hors-ligne » garde aussi les questions des quiz et le texte des devoirs.
- Hors ligne, on peut répondre à un quiz ou rédiger un devoir : l'envoi est mis en file (persistante, AsyncStorage) avec le message « Réponses enregistrées, elles seront corrigées dès le retour du réseau ».
- Au retour du réseau, `flushOutbox` envoie la file ; un bandeau annonce « Quiz corrigé : X % » ou « Devoir envoyé », et les caches (leçon, plan du cours, liste des cours) sont rafraîchis.
- Refus définitif du serveur (4xx, ex. quiz déjà réussi) : l'élément est retiré de la file et un message s'affiche. Réseau coupé ou erreur 5xx : on réessaie plus tard.
- Les réponses de code et les leçons de code n'ont pas de mode hors ligne.

## Limites
- Vérifiée avec TypeScript et dans un navigateur contre l'API réelle (écrans de 390 px). **Jamais essayée sur un iPhone ou un Android réel** : faites-le avant de publier.
- Pas d'éditeur de code interactif dans l'application (le code s'exécute sur le site).
