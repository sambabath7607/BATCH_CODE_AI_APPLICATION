import Constants from 'expo-constants';
import { Platform } from 'react-native';
import { cacheGet, cacheSet, clearAll, outboxList, outboxPush, outboxSet, QueuedAction } from './cache';
import { getLang, t } from './i18n';
import { getItem, removeItem, setItem } from './storage';

// ---------------------------------------------------------------- types

export type LessonKind = 'text' | 'video' | 'pdf' | 'quiz' | 'code' | 'devoir';

export interface User {
  id: number;
  username: string;
  first_name: string;
  role: string;
  email_verified: boolean;
}

export interface Course {
  id: number;
  slug: string;
  title: string;
  subtitle: string;
  category: string | null;
  instructor: string;
  level: string;
  level_label: string;
  price: string;
  average_rating: number | null;
  student_count: number;
  lesson_count: number;
}

export interface LessonSummary {
  id: number;
  title: string;
  kind: LessonKind;
  order: number;
  is_preview: boolean;
}

export interface Module {
  id: number;
  title: string;
  order: number;
  is_required?: boolean;
  lessons: LessonSummary[];
}

export interface CourseDetail extends Course {
  description: string;
  modules: Module[];
}

export interface Enrollment {
  id: number;
  course: Course;
  enrolled_at: string;
  completed_at: string | null;
  certificate_code: string | null;
  percent: number;
}

export interface EnrollmentDetail extends Enrollment {
  modules: Module[];
  done_lesson_ids: number[];
}

export interface Page<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface Submission {
  text: string;
  submitted_at: string;
  score: number | null;
  feedback: string;
  graded_at: string | null;
}

export interface Lesson {
  id: number;
  title: string;
  kind: LessonKind;
  content: string;
  video_url: string;
  video: { type: 'url' | 'file' | 'mux'; url: string; captions_url?: string } | null;
  pdf_url: string | null;
  starter_code: string;
  code_language: string;
  submission: Submission | null;
}

export interface Quiz {
  title: string;
  pass_mark: number;
  questions: { id: number; text: string; choices: { id: number; text: string }[] }[];
}

export interface QuizResult {
  id: number;
  score: number;
  passed: boolean;
}

export interface Conversation {
  id: number;
  course: { id: number; title: string };
  other: { id: number; username: string; name: string };
  unread: number;
  last_message_at: string;
  last: string;
}

export interface ChatMessage {
  id: number;
  sender: string;
  sender_id: number;
  body: string;
  created_at: string;
}

export interface LiveSession {
  id: number;
  title: string;
  description: string;
  kind: 'group' | 'one';
  course: { id: number; title: string };
  teacher: string;
  starts_at: string;
  duration_minutes: number;
  seats_left: number | null;
  booked: boolean;
  open: boolean;
  join_url: string | null;
}

export interface LoginResult {
  token: string;
  user: User;
}

// ---------------------------------------------------------------- configuration

const API_URL_KEY = 'apiUrlOverride';
const TOKEN_KEY = 'authToken';

const defaultApiUrl: string =
  (Constants.expoConfig?.extra as { apiUrl?: string } | undefined)?.apiUrl ?? 'http://localhost:8000';

let apiUrl = defaultApiUrl;
let token: string | null = null;
let unauthorizedHandler: (() => void) | null = null;

function clean(url: string): string {
  return url.trim().replace(/\/+$/, '');
}

export function getDefaultApiUrl(): string {
  return defaultApiUrl;
}

export function getApiUrl(): string {
  return apiUrl;
}

/** Charge l'adresse du serveur et le jeton enregistrés. À appeler au démarrage. */
export async function loadStoredConfig(): Promise<string | null> {
  const override = await getItem(API_URL_KEY);
  if (override) apiUrl = clean(override);
  token = await getItem(TOKEN_KEY);
  return token;
}

/** Une chaîne vide rétablit l'adresse par défaut (app.json). */
export async function setApiUrl(url: string): Promise<void> {
  const value = clean(url);
  if (!value) {
    apiUrl = defaultApiUrl;
    await removeItem(API_URL_KEY);
  } else {
    apiUrl = value;
    await setItem(API_URL_KEY, value);
  }
}

export async function setToken(value: string | null): Promise<void> {
  token = value;
  if (value) await setItem(TOKEN_KEY, value);
  else {
    await removeItem(TOKEN_KEY);
    await clearAll(); // données hors ligne : jamais conservées après la déconnexion
  }
}

/** Adresse complète d'un chemin renvoyé par l'API (vidéos, sous-titres). */
export function absoluteUrl(path: string): string {
  return /^https?:\/\//.test(path) ? path : `${apiUrl}${path}`;
}

export function onUnauthorized(handler: (() => void) | null) {
  unauthorizedHandler = handler;
}

// ---------------------------------------------------------------- client HTTP

export class ApiError extends Error {
  status: number;
  data: Record<string, unknown>;
  constructor(status: number, message: string, data: Record<string, unknown> = {}) {
    super(message);
    this.status = status;
    this.data = data;
  }
}

async function request<T>(method: string, path: string, body?: unknown, opts: { auth?: boolean } = {}): Promise<T> {
  const useAuth = opts.auth !== false;
  const headers: Record<string, string> = { Accept: 'application/json', 'Accept-Language': getLang() };
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  if (useAuth && token) headers.Authorization = `Bearer ${token}`;

  let res: Response;
  try {
    res = await fetch(`${apiUrl}${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    if (method === 'GET' && useAuth) {
      const cached = await cacheGet<T>(path);
      if (cached) {
        offlineListener?.(cached.at);
        return cached.data;
      }
    }
    throw new ApiError(0, t('net.unreachable'));
  }

  let data: Record<string, unknown> = {};
  if (res.status !== 204) {
    try {
      data = await res.json();
    } catch {
      data = {};
    }
  }

  if (!res.ok) {
    if (res.status === 401 && useAuth && token) {
      await setToken(null);
      unauthorizedHandler?.();
    }
    const detail = typeof data.detail === 'string' ? data.detail : t('net.http', { status: res.status });
    throw new ApiError(res.status, detail, data);
  }
  if (method === 'GET' && useAuth) void cacheSet(path, data);
  return data as T;
}

let offlineListener: ((cachedAt: number) => void) | null = null;
/** Appelé quand une réponse vient du cache faute de réseau. */
export function onServedFromCache(fn: ((cachedAt: number) => void) | null) {
  offlineListener = fn;
}

export interface OutboxOutcome {
  action: QueuedAction;
  ok: boolean;
  /** Réponse du serveur (résultat du quiz, devoir rendu…) quand ok. */
  data?: unknown;
  /** Message du serveur quand l'envoi est refusé. */
  error?: string;
}

const outboxListeners = new Set<(outcomes: OutboxOutcome[]) => void>();
/** Appelé après chaque envoi de la file (réussis ou refusés). Retourne la fonction de désinscription. */
export function onOutboxFlushed(fn: (outcomes: OutboxOutcome[]) => void): () => void {
  outboxListeners.add(fn);
  return () => {
    outboxListeners.delete(fn);
  };
}

let flushing: Promise<number> | null = null;

/**
 * Envoie les actions faites hors ligne. Retourne le nombre envoyées.
 * Refus définitif du serveur (4xx) : l'action est retirée de la file et signalée ; réseau coupé ou 5xx : elle reste.
 */
export function flushOutbox(): Promise<number> {
  if (!flushing) {
    flushing = doFlush().finally(() => {
      flushing = null;
    });
  }
  return flushing;
}

async function doFlush(): Promise<number> {
  const list = await outboxList();
  if (!list.length) return 0;
  const left: QueuedAction[] = [];
  const outcomes: OutboxOutcome[] = [];
  let stop = false;
  for (const action of list) {
    if (stop) {
      left.push(action);
      continue;
    }
    try {
      const data = await request('POST', action.path, action.body);
      outcomes.push({ action, ok: true, data });
    } catch (e) {
      if (e instanceof ApiError && e.status === 401) {
        stop = true; // session expirée : la déconnexion a vidé la file, on n'y écrit plus rien
      } else if (!(e instanceof ApiError) || e.status === 0 || e.status >= 500) {
        left.push(action);
        if (e instanceof ApiError && e.status === 0) stop = true; // toujours hors ligne : inutile d'insister
      } else {
        outcomes.push({ action, ok: false, error: e.message });
      }
    }
  }
  if (token) await outboxSet(left);
  if (outcomes.length) {
    for (const fn of outboxListeners) fn(outcomes);
    void refreshAfterFlush(outcomes);
  }
  return outcomes.filter((o) => o.ok).length;
}

/** Remet à jour les caches touchés par les actions envoyées (leçon, plan du cours, liste des cours). */
async function refreshAfterFlush(outcomes: OutboxOutcome[]) {
  const lessons = new Set<number>();
  const enrollments = new Set<string>();
  for (const { action, ok } of outcomes) {
    if (!ok) continue;
    if (action.lessonId) lessons.add(action.lessonId);
    if (action.enrollmentId !== undefined) enrollments.add(String(action.enrollmentId));
  }
  try {
    for (const id of lessons) await api.lesson(id);
    for (const id of enrollments) await api.enrollment(id);
    await api.enrollments(1);
  } catch {
    /* ce n'est qu'un rafraîchissement */
  }
}

const get = <T>(path: string) => request<T>('GET', path);
const post = <T>(path: string, body?: unknown, opts?: { auth?: boolean }) => request<T>('POST', path, body ?? {}, opts);

// ---------------------------------------------------------------- endpoints

/** Contexte gardé avec une action en file : plan du cours à rafraîchir, titre pour les messages. */
export interface OfflineCtx {
  enrollmentId?: number | string;
  label?: string;
}

export const api = {
  login: (username: string, password: string, code?: string) =>
    post<LoginResult>(
      '/api/auth/login/',
      { username, password, ...(code ? { code } : {}), device: `Batch Code IA (${Platform.OS})` },
      { auth: false },
    ),
  logout: () => post<void>('/api/auth/logout/'),
  unregisterPush: (token: string) => request<void>('DELETE', '/api/me/push-token/', { token }),
  registerPush: (token: string, platform: string) => post<void>('/api/me/push-token/', { token, platform }),
  me: () => get<User>('/api/me/'),

  enrollments: (page = 1) => get<Page<Enrollment>>(`/api/me/enrollments/?page=${page}`),
  enrollment: (id: number | string) => get<EnrollmentDetail>(`/api/me/enrollments/${id}/`),

  courses: (q = '', page = 1) =>
    get<Page<Course>>(`/api/courses/?page=${page}${q ? `&q=${encodeURIComponent(q)}` : ''}`),
  course: (slug: string) => get<CourseDetail>(`/api/courses/${encodeURIComponent(slug)}/`),

  lesson: (id: number | string) => get<Lesson>(`/api/lessons/${id}/`),
  /** Sans réseau, la leçon est marquée terminée localement et envoyée au retour de la connexion. */
  complete: async (id: number | string, seconds = 0, ctx: OfflineCtx = {}): Promise<Enrollment | null> => {
    const path = `/api/lessons/${id}/complete/`;
    try {
      return await post<Enrollment>(path, { seconds });
    } catch (e) {
      if (e instanceof ApiError && e.status === 0) {
        await outboxPush({ path, body: { seconds }, at: Date.now(), kind: 'lesson', lessonId: Number(id), ...ctx });
        return null;
      }
      throw e;
    }
  },
  quiz: (id: number | string) => get<Quiz>(`/api/lessons/${id}/quiz/`),
  /** Sans réseau, les réponses sont mises en file et corrigées au retour de la connexion (retourne null). */
  submitQuiz: async (id: number | string, answers: Record<string, number>, ctx: OfflineCtx = {}): Promise<QuizResult | null> => {
    const path = `/api/lessons/${id}/quiz/`;
    try {
      return await post<QuizResult>(path, { answers });
    } catch (e) {
      if (e instanceof ApiError && e.status === 0) {
        await outboxPush({ path, body: { answers }, at: Date.now(), kind: 'quiz', lessonId: Number(id), ...ctx });
        return null;
      }
      throw e;
    }
  },
  conversations: () => get<Conversation[]>('/api/conversations/'),
  conversation: (id: number | string) =>
    get<{ conversation: Conversation; messages: ChatMessage[]; open: boolean }>(`/api/conversations/${id}/messages/`),
  sendMessage: (id: number | string, body: string) => post<ChatMessage>(`/api/conversations/${id}/messages/`, { body }),
  startConversation: (courseId: number) => post<Conversation>(`/api/courses/${courseId}/conversation/`),

  live: () => get<LiveSession[]>('/api/live/'),
  bookLive: (id: number) => post<LiveSession>(`/api/live/${id}/book/`),
  /** Sans réseau, le devoir est mis en file et envoyé au retour de la connexion (retourne null). */
  submitAssignment: async (id: number | string, text: string, ctx: OfflineCtx = {}): Promise<Submission | null> => {
    const path = `/api/lessons/${id}/assignment/`;
    try {
      return await post<Submission>(path, { text });
    } catch (e) {
      if (e instanceof ApiError && e.status === 0) {
        await outboxPush({ path, body: { text }, at: Date.now(), kind: 'assignment', lessonId: Number(id), ...ctx });
        return null;
      }
      throw e;
    }
  },
};

export function errorMessage(e: unknown): string {
  return e instanceof Error ? e.message : t('common.error');
}

export function formatPrice(price: string): string {
  const n = Number(price);
  if (!n) return t('common.free');
  return getLang() === 'fr' ? `${n.toFixed(2).replace('.', ',')} $` : `$${n.toFixed(2)}`;
}
