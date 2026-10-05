import AsyncStorage from '@react-native-async-storage/async-storage';

/**
 * Cache hors ligne : les réponses GET déjà vues sont gardées sur l'appareil, et les « leçon terminée », quiz et devoirs faits
 * sans réseau attendent dans une file d'envoi. Tout est vidé à la déconnexion.
 */
const PREFIX = 'cache:';
const OUTBOX = 'outbox';
const DOWNLOADS = 'downloads';

export async function cacheSet(path: string, data: unknown): Promise<void> {
  try {
    await AsyncStorage.setItem(PREFIX + path, JSON.stringify({ at: Date.now(), data }));
  } catch {
    /* disque plein : on continue sans cache */
  }
}

export async function cacheGet<T>(path: string): Promise<{ data: T; at: number } | null> {
  try {
    const raw = await AsyncStorage.getItem(PREFIX + path);
    return raw ? (JSON.parse(raw) as { data: T; at: number }) : null;
  } catch {
    return null;
  }
}

export interface QueuedAction {
  path: string;
  body: Record<string, unknown>;
  at: number;
  /** Nature de l'action ; absente = leçon terminée (anciennes files). */
  kind?: 'lesson' | 'quiz' | 'assignment';
  lessonId?: number;
  enrollmentId?: number | string;
  /** Titre de la leçon, pour les messages. */
  label?: string;
}

export async function outboxList(): Promise<QueuedAction[]> {
  try {
    const raw = await AsyncStorage.getItem(OUTBOX);
    return raw ? (JSON.parse(raw) as QueuedAction[]) : [];
  } catch {
    return [];
  }
}

export async function outboxPush(action: QueuedAction): Promise<void> {
  const list = await outboxList();
  const i = list.findIndex((a) => a.path === action.path);
  if (i === -1) list.push(action);
  // une leçon n'a besoin d'être envoyée qu'une fois ; pour un quiz ou un devoir, la dernière version remplace la précédente
  else if (action.kind === 'quiz' || action.kind === 'assignment') list[i] = action;
  await AsyncStorage.setItem(OUTBOX, JSON.stringify(list));
}

export async function outboxSet(list: QueuedAction[]): Promise<void> {
  await AsyncStorage.setItem(OUTBOX, JSON.stringify(list));
}

export async function markDownloaded(enrollmentId: number | string, lessonIds: number[]): Promise<void> {
  const all = await downloads();
  all[String(enrollmentId)] = { at: Date.now(), lessons: lessonIds };
  await AsyncStorage.setItem(DOWNLOADS, JSON.stringify(all));
}

export async function downloads(): Promise<Record<string, { at: number; lessons: number[] }>> {
  try {
    const raw = await AsyncStorage.getItem(DOWNLOADS);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

export async function clearAll(): Promise<void> {
  try {
    const keys = await AsyncStorage.getAllKeys();
    await AsyncStorage.multiRemove(keys.filter((k) => k.startsWith(PREFIX) || k === OUTBOX || k === DOWNLOADS));
  } catch {
    /* ignoré */
  }
}
