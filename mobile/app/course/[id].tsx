import { useFocusEffect, useLocalSearchParams, useNavigation, useRouter } from 'expo-router';
import React, { useCallback, useEffect, useRef, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { api, ApiError, errorMessage, onOutboxFlushed } from '../../src/api';
import { downloads, markDownloaded } from '../../src/cache';
import { useLoad } from '../../src/hooks';
import { nextLesson } from '../../src/outline';
import { colors, radius, space } from '../../src/theme';
import { useI18n } from '../../src/i18n';
import { Badge, Button, Card, ErrorBox, kindLabel, Loading, ProgressBar, refreshControl } from '../../src/ui';

export default function CourseOutline() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const router = useRouter();
  const navigation = useNavigation();
  const { t, locale } = useI18n();
  const { data, error, loading, refreshing, reload, retry } = useLoad(() => api.enrollment(id), [id]);

  // Recharge la progression quand on revient d'une leçon.
  const first = useRef(true);
  useFocusEffect(
    useCallback(() => {
      if (first.current) first.current = false;
      else reload();
      // eslint-disable-next-line react-hooks/exhaustive-deps
    }, []),
  );

  // Quiz / devoirs / leçons envoyés au retour du réseau : on actualise la progression.
  useEffect(() => onOutboxFlushed(() => reload()), [reload]);

  useEffect(() => {
    if (data) navigation.setOptions({ title: data.course.title });
  }, [data, navigation]);

  const [offlineAt, setOfflineAt] = useState<number | null>(null);
  const [progress, setProgress] = useState<string>('');
  const [chatError, setChatError] = useState('');
  useEffect(() => {
    void downloads().then((all) => setOfflineAt(all[String(id)]?.at ?? null));
  }, [id]);

  /** Télécharge toutes les leçons du cours (texte, code, quiz) pour les lire sans réseau. */
  async function download() {
    if (!data) return;
    const lessons = data.modules.flatMap((m) => m.lessons);
    const saved: number[] = [];
    try {
      for (let i = 0; i < lessons.length; i += 1) {
        setProgress(t('outline.downloading', { i: i + 1, n: lessons.length }));
        try {
          await api.lesson(lessons[i].id);
          if (lessons[i].kind === 'quiz') {
            // questions du quiz gardées pour pouvoir y répondre sans réseau (un quiz sans questions publiées : on l'ignore)
            try {
              await api.quiz(lessons[i].id);
            } catch (e) {
              if (!(e instanceof ApiError && e.status === 404)) throw e;
            }
          }
          saved.push(lessons[i].id);
        } catch (e) {
          // leçon verrouillée (prérequis) : elle sera téléchargeable une fois le prérequis terminé
          if (!(e instanceof ApiError && e.status === 403)) throw e;
        }
      }
      await markDownloaded(id, saved);
      setOfflineAt(Date.now());
      setProgress(saved.length < lessons.length ? t('outline.partial', { saved: saved.length, n: lessons.length }) : '');
    } catch (e) {
      setProgress(t('outline.failed', { message: errorMessage(e) }));
    }
  }

  async function writeToTeacher() {
    if (!data) return;
    setChatError('');
    try {
      const conv = await api.startConversation(data.course.id);
      router.push(`/messages/${conv.id}`);
    } catch (e) {
      setChatError(errorMessage(e));
    }
  }

  if (loading) return <Loading />;
  if (error && !data) return <ErrorBox message={error} onRetry={retry} />;
  if (!data) return null;

  const next = nextLesson(data.modules, data.done_lesson_ids);
  const open = (lessonId: number) => router.push(`/lesson/${lessonId}?enrollment=${data.id}`);

  return (
    <ScrollView
      contentContainerStyle={styles.wrap}
      refreshControl={refreshControl(refreshing, reload)}
    >
      <Card style={{ gap: space.sm }}>
        <Text style={styles.title}>{data.course.title}</Text>
        <Text style={styles.muted}>{data.course.instructor}</Text>
        <ProgressBar percent={data.percent} />
        <Text style={styles.percent}>{t('outline.percentDone', { percent: data.percent })}</Text>
        {data.completed_at ? (
          <Badge text={data.certificate_code ? t('outline.certificate', { code: data.certificate_code }) : t('outline.courseDone')} color={colors.green} />
        ) : null}
        {next ? (
          <View style={{ marginTop: space.sm }}>
            <Button
              title={data.done_lesson_ids.length ? t('outline.continue', { title: next.title }) : t('outline.start', { title: next.title })}
              onPress={() => open(next.id)}
            />
          </View>
        ) : (
          <Text style={[styles.muted, { marginTop: space.sm }]}>{t('outline.allDone')}</Text>
        )}
      </Card>

      <Card style={{ gap: space.sm }}>
        <Button title={t('outline.writeTeacher')} variant="ghost" onPress={writeToTeacher} />
        {!!chatError && <Text style={styles.muted}>{chatError}</Text>}
        <Button
          title={offlineAt ? t('outline.updateDownload') : t('outline.download')}
          variant="ghost"
          onPress={download}
          disabled={!!progress && !progress.startsWith(t('outline.failed', { message: '' }))}
        />
        {!!progress && <Text style={styles.muted}>{progress}</Text>}
        {!!offlineAt && !progress && (
          <Text style={styles.muted}>{t('outline.availableOffline', { date: new Date(offlineAt).toLocaleDateString(locale) })}</Text>
        )}
      </Card>

      {data.modules.map((m) => (
        <View key={m.id} style={{ gap: space.sm }}>
          <Text style={styles.module}>{m.title}</Text>
          <Card style={{ padding: 0, overflow: 'hidden' }}>
            {m.lessons.map((l, i) => {
              const done = data.done_lesson_ids.includes(l.id);
              return (
                <Pressable
                  key={l.id}
                  onPress={() => open(l.id)}
                  accessibilityRole="button"
                  accessibilityLabel={done ? t('outline.lessonDoneA11y', { title: l.title }) : l.title}
                  style={({ pressed }) => [
                    styles.lesson,
                    i > 0 && { borderTopWidth: 1, borderTopColor: colors.border },
                    pressed && { backgroundColor: colors.cardAlt },
                  ]}
                >
                  <View style={[styles.check, done && { backgroundColor: colors.green, borderColor: colors.green }]}>
                    {done && <Text style={styles.checkMark}>✓</Text>}
                  </View>
                  <Text style={styles.lessonTitle} numberOfLines={2}>
                    {l.title}
                  </Text>
                  <Text style={styles.kind}>{kindLabel(t, l.kind)}</Text>
                </Pressable>
              );
            })}
          </Card>
        </View>
      ))}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  wrap: { padding: space.lg, gap: space.lg },
  title: { color: colors.text, fontSize: 22, fontWeight: '800' },
  muted: { color: colors.muted, fontSize: 14 },
  percent: { color: colors.text, fontWeight: '600' },
  module: { color: colors.violet, fontSize: 14, fontWeight: '700', textTransform: 'uppercase', letterSpacing: 0.5 },
  lesson: { flexDirection: 'row', alignItems: 'center', gap: space.md, padding: space.lg },
  check: {
    width: 24,
    height: 24,
    borderRadius: radius.sm,
    borderWidth: 2,
    borderColor: colors.border,
    alignItems: 'center',
    justifyContent: 'center',
  },
  checkMark: { color: '#04210f', fontWeight: '900', fontSize: 14 },
  lessonTitle: { color: colors.text, fontSize: 15, flex: 1 },
  kind: { color: colors.muted, fontSize: 12 },
});
