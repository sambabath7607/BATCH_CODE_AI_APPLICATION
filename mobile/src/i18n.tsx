import AsyncStorage from '@react-native-async-storage/async-storage';
import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';

/**
 * Mini-i18n sans dépendance native : dictionnaire {fr, en}, `t(clé, params)`, fournisseur + hook.
 * Le français est la langue par défaut ; ses textes sont la référence (l'anglais doit avoir les mêmes clés).
 */
export type Lang = 'fr' | 'en';
const LANG_KEY = 'lang';

const fr = {
  // général
  'common.retry': 'Réessayer',
  'common.back': 'Retour',
  'common.error': 'Une erreur est survenue.',
  'common.free': 'Gratuit',
  'lang.label': 'Langue',
  'lang.fr': 'Français',
  'lang.en': 'English',

  // réseau
  'net.unreachable': 'Impossible de joindre le serveur. Vérifiez votre connexion.',
  'net.http': 'Erreur {status}',
  'net.offlineBar': 'Hors ligne : les cours téléchargés restent disponibles.',

  // onglets / écrans
  'tab.courses': 'Mes cours',
  'tab.catalogue': 'Catalogue',
  'tab.live': 'Séances',
  'tab.messages': 'Messages',
  'tab.profile': 'Profil',
  'screen.course': 'Mon cours',
  'screen.lesson': 'Leçon',
  'screen.courseDetail': 'Cours',
  'screen.conversation': 'Conversation',

  // types de leçon
  'kind.text': 'Texte',
  'kind.video': 'Vidéo',
  'kind.pdf': 'PDF',
  'kind.quiz': 'Quiz',
  'kind.code': 'Code',
  'kind.devoir': 'Devoir',

  // connexion
  'login.subtitle': 'Apprenez à coder, à votre rythme.',
  'login.username': 'Nom d’utilisateur',
  'login.usernamePlaceholder': 'Votre identifiant',
  'login.password': 'Mot de passe',
  'login.passwordPlaceholder': 'Votre mot de passe',
  'login.codeLabel': 'Code de vérification',
  'login.codeHint': 'Entrez le code à 6 chiffres affiché par votre application d’authentification.',
  'login.codeA11y': 'Code à 6 chiffres',
  'login.needCredentials': 'Entrez votre nom d’utilisateur et votre mot de passe.',
  'login.needCode': 'Entrez le code à 6 chiffres.',
  'login.submit': 'Se connecter',
  'login.submitCode': 'Valider le code',
  'login.advancedShow': 'Options avancées',
  'login.advancedHide': 'Masquer les options avancées',
  'login.server': 'Serveur',
  'login.serverHint': 'Laissez vide pour utiliser l’adresse par défaut ({url}).',

  // mes cours
  'courses.empty': 'Vous n’avez pas encore de cours. Parcourez le catalogue pour en découvrir.',
  'courses.done': 'Terminé',

  // catalogue
  'catalogue.search': 'Rechercher un cours',
  'catalogue.noMatch': 'Aucun cours ne correspond à votre recherche.',
  'catalogue.none': 'Aucun cours disponible.',
  'lessons_one': '{n} leçon',
  'lessons_other': '{n} leçons',
  'places_one': '{n} place',
  'places_other': '{n} places',

  // détail du cours (catalogue)
  'detail.notFound': 'Cours introuvable.',
  'detail.buyOnWeb': 'L’achat se fait sur le site web',
  'detail.description': 'Description',
  'detail.program': 'Programme',
  'detail.preview': 'Aperçu · ',

  // plan du cours
  'outline.percentDone': '{percent} % terminé',
  'outline.certificate': 'Certificat : {code}',
  'outline.courseDone': 'Cours terminé',
  'outline.continue': 'Continuer : {title}',
  'outline.start': 'Commencer : {title}',
  'outline.allDone': 'Toutes les leçons sont terminées. Bravo !',
  'outline.writeTeacher': 'Écrire à mon professeur',
  'outline.download': 'Télécharger pour le hors-ligne',
  'outline.updateDownload': 'Mettre à jour le téléchargement',
  'outline.downloading': 'Téléchargement… {i} / {n}',
  'outline.partial': '{saved} leçon(s) sur {n} téléchargée(s) ; les autres sont verrouillées.',
  'outline.failed': 'Échec : {message}',
  'outline.availableOffline': 'Disponible hors ligne (téléchargé le {date}).',
  'outline.lessonDoneA11y': '{title}, terminée',

  // leçon
  'lesson.done': 'Leçon terminée',
  'lesson.openVideo': 'Ouvrir la vidéo',
  'lesson.captions': 'Des sous-titres sont disponibles sur le site.',
  'lesson.openPdf': 'Ouvrez ce PDF sur le site.',
  'lesson.starterCode': 'Code de départ ({lang})',
  'lesson.starterCodeA11y': 'Code de départ',
  'lesson.noStarter': '(aucun code de départ)',
  'lesson.runOnSite': 'Exécutez le code dans l’atelier du site.',
  'lesson.markDone': 'Marquer comme terminée',
  'lesson.doneQueued': '✓ Leçon terminée (sera enregistrée au retour de la connexion)',
  'lesson.doneOk': '✓ Leçon terminée',
  'lesson.next': 'Leçon suivante : {title}',
  'lesson.backToCourse': 'Retour au cours',

  // quiz
  'quiz.notFound': 'Quiz introuvable.',
  'quiz.congrats': 'Bravo, quiz réussi !',
  'quiz.notYet': 'Pas encore réussi',
  'quiz.passMark': 'Seuil de réussite : {mark} %',
  'quiz.retry': 'Réessayer',
  'quiz.header': '{title} · seuil de réussite {mark} %',
  'quiz.submit': 'Valider mes réponses',
  'quiz.answerAll': 'Répondez à toutes les questions pour valider.',
  'quiz.queued': 'Réponses enregistrées, elles seront corrigées dès le retour du réseau.',
  'quiz.offlineUnavailable': 'Ce quiz n’est pas disponible hors ligne. Téléchargez le cours quand vous avez du réseau.',

  // devoir
  'assign.grade': 'Note',
  'assign.teacherComment': 'Commentaire du professeur',
  'assign.submittedPending': 'Rendu, en attente de correction',
  'assign.yourAnswer': 'Votre réponse',
  'assign.placeholder': 'Écrivez votre réponse ici…',
  'assign.needText': 'Écrivez votre réponse.',
  'assign.sent': '✓ Devoir envoyé',
  'assign.queued': 'Devoir enregistré, il sera envoyé dès le retour du réseau.',
  'assign.update': 'Mettre à jour mon devoir',
  'assign.send': 'Envoyer mon devoir',

  // file d'attente hors ligne
  'outbox.quizGraded': 'Quiz corrigé : {score} %',
  'outbox.quizGradedTitle': 'Quiz corrigé : {score} % ({title})',
  'outbox.quizPassed': ' — réussi !',
  'outbox.assignmentSent': 'Devoir envoyé : {title}',
  'outbox.rejected': 'Envoi refusé ({title}) : {message}',
  'outbox.rejectedNoTitle': 'Envoi refusé : {message}',
  'outbox.untitled': 'leçon {id}',

  // messages
  'messages.empty': 'Aucune conversation. Depuis un cours, écrivez à votre professeur.',
  'thread.first': 'Écrivez le premier message.',
  'thread.placeholder': 'Votre message',
  'thread.send': 'Envoyer',
  'thread.closed': 'Conversation fermée : l’inscription au cours n’est plus active.',

  // séances
  'live.empty': 'Aucune séance prévue. Votre professeur peut en planifier ; vous serez prévenu.',
  'live.one': 'Rendez-vous',
  'live.group': 'Classe',
  'live.booked': 'Inscrit',
  'live.join': 'Rejoindre la salle',
  'live.opensSoon': 'La salle ouvre 15 min avant',
  'live.full': 'Complet',
  'live.book': 'Je m’inscris',

  // profil
  'profile.username': 'Nom d’utilisateur',
  'profile.firstName': 'Prénom',
  'profile.role': 'Rôle',
  'profile.logout': 'Se déconnecter',
  'profile.server': 'Serveur : {url}',
  'role.student': 'Étudiant',
  'role.instructor': 'Professeur',
  'role.admin': 'Administrateur',
} as const;

export type Key = keyof typeof fr;

const en: Record<Key, string> = {
  'common.retry': 'Retry',
  'common.back': 'Back',
  'common.error': 'Something went wrong.',
  'common.free': 'Free',
  'lang.label': 'Language',
  'lang.fr': 'Français',
  'lang.en': 'English',

  'net.unreachable': 'Cannot reach the server. Check your connection.',
  'net.http': 'Error {status}',
  'net.offlineBar': 'Offline: downloaded courses are still available.',

  'tab.courses': 'My courses',
  'tab.catalogue': 'Catalogue',
  'tab.live': 'Sessions',
  'tab.messages': 'Messages',
  'tab.profile': 'Profile',
  'screen.course': 'My course',
  'screen.lesson': 'Lesson',
  'screen.courseDetail': 'Course',
  'screen.conversation': 'Conversation',

  'kind.text': 'Text',
  'kind.video': 'Video',
  'kind.pdf': 'PDF',
  'kind.quiz': 'Quiz',
  'kind.code': 'Code',
  'kind.devoir': 'Assignment',

  'login.subtitle': 'Learn to code, at your own pace.',
  'login.username': 'Username',
  'login.usernamePlaceholder': 'Your username',
  'login.password': 'Password',
  'login.passwordPlaceholder': 'Your password',
  'login.codeLabel': 'Verification code',
  'login.codeHint': 'Enter the 6-digit code shown by your authenticator app.',
  'login.codeA11y': '6-digit code',
  'login.needCredentials': 'Enter your username and password.',
  'login.needCode': 'Enter the 6-digit code.',
  'login.submit': 'Sign in',
  'login.submitCode': 'Verify code',
  'login.advancedShow': 'Advanced options',
  'login.advancedHide': 'Hide advanced options',
  'login.server': 'Server',
  'login.serverHint': 'Leave empty to use the default address ({url}).',

  'courses.empty': 'You have no courses yet. Browse the catalogue to discover some.',
  'courses.done': 'Completed',

  'catalogue.search': 'Search for a course',
  'catalogue.noMatch': 'No course matches your search.',
  'catalogue.none': 'No courses available.',
  'lessons_one': '{n} lesson',
  'lessons_other': '{n} lessons',
  'places_one': '{n} seat',
  'places_other': '{n} seats',

  'detail.notFound': 'Course not found.',
  'detail.buyOnWeb': 'Purchases are made on the website',
  'detail.description': 'Description',
  'detail.program': 'Syllabus',
  'detail.preview': 'Preview · ',

  'outline.percentDone': '{percent} % complete',
  'outline.certificate': 'Certificate: {code}',
  'outline.courseDone': 'Course completed',
  'outline.continue': 'Continue: {title}',
  'outline.start': 'Start: {title}',
  'outline.allDone': 'All lessons are complete. Well done!',
  'outline.writeTeacher': 'Message my teacher',
  'outline.download': 'Download for offline use',
  'outline.updateDownload': 'Update download',
  'outline.downloading': 'Downloading… {i} / {n}',
  'outline.partial': '{saved} of {n} lesson(s) downloaded; the others are locked.',
  'outline.failed': 'Failed: {message}',
  'outline.availableOffline': 'Available offline (downloaded on {date}).',
  'outline.lessonDoneA11y': '{title}, completed',

  'lesson.done': 'Lesson completed',
  'lesson.openVideo': 'Open the video',
  'lesson.captions': 'Captions are available on the website.',
  'lesson.openPdf': 'Open this PDF on the website.',
  'lesson.starterCode': 'Starter code ({lang})',
  'lesson.starterCodeA11y': 'Starter code',
  'lesson.noStarter': '(no starter code)',
  'lesson.runOnSite': 'Run the code in the website workshop.',
  'lesson.markDone': 'Mark as completed',
  'lesson.doneQueued': '✓ Lesson completed (will be saved when the connection returns)',
  'lesson.doneOk': '✓ Lesson completed',
  'lesson.next': 'Next lesson: {title}',
  'lesson.backToCourse': 'Back to course',

  'quiz.notFound': 'Quiz not found.',
  'quiz.congrats': 'Well done, quiz passed!',
  'quiz.notYet': 'Not passed yet',
  'quiz.passMark': 'Pass mark: {mark} %',
  'quiz.retry': 'Try again',
  'quiz.header': '{title} · pass mark {mark} %',
  'quiz.submit': 'Submit my answers',
  'quiz.answerAll': 'Answer every question to submit.',
  'quiz.queued': 'Answers saved; they will be graded as soon as the network is back.',
  'quiz.offlineUnavailable': 'This quiz is not available offline. Download the course while you have a connection.',

  'assign.grade': 'Grade',
  'assign.teacherComment': 'Teacher’s feedback',
  'assign.submittedPending': 'Submitted, awaiting grading',
  'assign.yourAnswer': 'Your answer',
  'assign.placeholder': 'Write your answer here…',
  'assign.needText': 'Write your answer.',
  'assign.sent': '✓ Assignment sent',
  'assign.queued': 'Assignment saved; it will be sent as soon as the network is back.',
  'assign.update': 'Update my assignment',
  'assign.send': 'Send my assignment',

  'outbox.quizGraded': 'Quiz graded: {score} %',
  'outbox.quizGradedTitle': 'Quiz graded: {score} % ({title})',
  'outbox.quizPassed': ' — passed!',
  'outbox.assignmentSent': 'Assignment sent: {title}',
  'outbox.rejected': 'Submission rejected ({title}): {message}',
  'outbox.rejectedNoTitle': 'Submission rejected: {message}',
  'outbox.untitled': 'lesson {id}',

  'messages.empty': 'No conversations. From a course, write to your teacher.',
  'thread.first': 'Write the first message.',
  'thread.placeholder': 'Your message',
  'thread.send': 'Send',
  'thread.closed': 'Conversation closed: your enrolment in the course is no longer active.',

  'live.empty': 'No sessions scheduled. Your teacher can plan some; you will be notified.',
  'live.one': 'Appointment',
  'live.group': 'Class',
  'live.booked': 'Registered',
  'live.join': 'Join the room',
  'live.opensSoon': 'The room opens 15 min before',
  'live.full': 'Full',
  'live.book': 'Sign me up',

  'profile.username': 'Username',
  'profile.firstName': 'First name',
  'profile.role': 'Role',
  'profile.logout': 'Sign out',
  'profile.server': 'Server: {url}',
  'role.student': 'Student',
  'role.instructor': 'Teacher',
  'role.admin': 'Administrator',
};

const dictionaries: Record<Lang, Record<string, string>> = { fr, en };

/** Langue de l'appareil : « fr… » → français, autre → anglais, inconnue → français. */
export function deviceLang(): Lang {
  try {
    const loc = Intl.DateTimeFormat().resolvedOptions().locale;
    if (!loc) return 'fr';
    return loc.toLowerCase().startsWith('fr') ? 'fr' : 'en';
  } catch {
    return 'fr';
  }
}

let current: Lang = deviceLang();

export function getLang(): Lang {
  return current;
}

/** Locale pour dates et nombres. */
export function dateLocale(lang: Lang = current): string {
  return lang === 'fr' ? 'fr-CA' : 'en-CA';
}

function format(template: string, params?: Record<string, string | number>): string {
  if (!params) return template;
  return template.replace(/\{(\w+)\}/g, (m, k: string) => (k in params ? String(params[k]) : m));
}

/** Traduction hors composant (client HTTP, tâches de fond) ; utilise la langue courante. */
export function t(key: Key, params?: Record<string, string | number>): string {
  return format(dictionaries[current][key] ?? fr[key], params);
}

/** Pluriel : français → singulier pour 0 et 1 ; anglais → singulier pour 1 seulement. */
export function tn(base: 'lessons' | 'places', n: number, params?: Record<string, string | number>): string {
  const one = current === 'fr' ? n <= 1 : n === 1;
  return t(`${base}_${one ? 'one' : 'other'}` as Key, { n, ...params });
}

interface I18nState {
  lang: Lang;
  setLang: (l: Lang) => void;
  t: typeof t;
  tn: typeof tn;
  locale: string;
}

const Ctx = createContext<I18nState>({ lang: current, setLang: () => {}, t, tn, locale: dateLocale() });

export function I18nProvider({ children }: { children: React.ReactNode }) {
  const [lang, setLangState] = useState<Lang>(current);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    (async () => {
      try {
        const stored = await AsyncStorage.getItem(LANG_KEY);
        if (stored === 'fr' || stored === 'en') {
          current = stored;
          setLangState(stored);
        }
      } catch {
        /* langue de l'appareil */
      }
      setReady(true);
    })();
  }, []);

  const setLang = useCallback((l: Lang) => {
    current = l;
    setLangState(l);
    AsyncStorage.setItem(LANG_KEY, l).catch(() => {});
  }, []);

  // `t` et `tn` lisent la langue courante ; on recrée la valeur à chaque changement pour re-rendre les écrans.
  const value = useMemo<I18nState>(
    () => ({ lang, setLang, t: (k, p) => t(k, p), tn: (b, n, p) => tn(b, n, p), locale: dateLocale(lang) }),
    [lang, setLang],
  );
  if (!ready) return null;
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export const useI18n = () => useContext(Ctx);
