import NetInfo from '@react-native-community/netinfo';
import React, { createContext, useContext, useEffect, useRef, useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { flushOutbox, onOutboxFlushed, OutboxOutcome, QuizResult } from './api';
import { t, useI18n } from './i18n';
import { colors, space } from './theme';

const Ctx = createContext(true);

interface Toast {
  id: number;
  text: string;
  ok: boolean;
}

/** Message affiché pour une action de la file qui vient d'être envoyée (ou refusée). */
function describe(o: OutboxOutcome): Toast | null {
  const { action } = o;
  const title = action.label ?? t('outbox.untitled', { id: action.lessonId ?? '' });
  if (!o.ok) {
    return { id: 0, ok: false, text: action.label ? t('outbox.rejected', { title, message: o.error ?? '' }) : t('outbox.rejectedNoTitle', { message: o.error ?? '' }) };
  }
  if (action.kind === 'quiz') {
    const r = o.data as QuizResult | undefined;
    if (!r || typeof r.score !== 'number') return null;
    const base = action.label ? t('outbox.quizGradedTitle', { score: r.score, title }) : t('outbox.quizGraded', { score: r.score });
    return { id: 0, ok: true, text: base + (r.passed ? t('outbox.quizPassed') : '') };
  }
  if (action.kind === 'assignment') return { id: 0, ok: true, text: t('outbox.assignmentSent', { title }) };
  return null; // leçon terminée : pas de message
}

/** Suit l'état du réseau, envoie les actions en attente dès que la connexion revient et en annonce le résultat. */
export function OnlineProvider({ children }: { children: React.ReactNode }) {
  const { t: tr } = useI18n();
  const [online, setOnline] = useState(true);
  const [toasts, setToasts] = useState<Toast[]>([]);
  const seq = useRef(0);

  useEffect(() => {
    return NetInfo.addEventListener((state) => {
      const ok = state.isConnected !== false && state.isInternetReachable !== false;
      setOnline(ok);
      if (ok) void flushOutbox();
    });
  }, []);

  useEffect(() => {
    return onOutboxFlushed((outcomes) => {
      const fresh = outcomes.map(describe).filter((x): x is Toast => !!x).map((x) => ({ ...x, id: ++seq.current }));
      if (!fresh.length) return;
      setToasts((cur) => [...cur, ...fresh]);
      for (const f of fresh) setTimeout(() => setToasts((cur) => cur.filter((x) => x.id !== f.id)), 8000);
    });
  }, []);

  return (
    <Ctx.Provider value={online}>
      {!online && (
        <View style={styles.bar} accessibilityRole="alert">
          <Text style={styles.text}>{tr('net.offlineBar')}</Text>
        </View>
      )}
      {toasts.map((x) => (
        <Pressable
          key={x.id}
          onPress={() => setToasts((cur) => cur.filter((y) => y.id !== x.id))}
          style={[styles.toast, { borderColor: x.ok ? colors.green : colors.red }]}
          accessibilityRole="alert"
        >
          <Text style={styles.text}>{x.text}</Text>
        </Pressable>
      ))}
      {children}
    </Ctx.Provider>
  );
}

export const useOnline = () => useContext(Ctx);

const styles = StyleSheet.create({
  bar: { backgroundColor: colors.cardAlt, paddingVertical: space.sm, paddingHorizontal: space.lg },
  toast: {
    backgroundColor: colors.card,
    borderWidth: 1,
    paddingVertical: space.sm,
    paddingHorizontal: space.lg,
  },
  text: { color: colors.text, fontSize: 13, textAlign: 'center' },
});
