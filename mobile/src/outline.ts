import { LessonSummary, Module } from './api';

export function flatLessons(modules: Module[]): LessonSummary[] {
  return modules.flatMap((m) => m.lessons);
}

/** Première leçon non terminée (en partant de `afterId` si fourni). */
export function nextLesson(modules: Module[], done: number[], afterId?: number): LessonSummary | null {
  const all = flatLessons(modules);
  const start = afterId ? all.findIndex((l) => l.id === afterId) + 1 : 0;
  return all.slice(start).find((l) => !done.includes(l.id)) ?? null;
}
