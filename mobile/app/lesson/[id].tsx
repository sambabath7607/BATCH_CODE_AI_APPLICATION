import { useLocalSearchParams, useNavigation, useRouter } from 'expo-router';
import React, { useEffect, useState } from 'react';
import { Linking, Platform, ScrollView, StyleSheet, Text, TextInput, View } from 'react-native';
import { absoluteUrl, api, errorMessage, Lesson, onOutboxFlushed, Quiz, QuizResult, Submission } from '../../src/api';
import { useLoad } from '../../src/hooks';
import { outboxList } from '../../src/cache';
import { useI18n } from '../../src/i18n';
import { nextLesson } from '../../src/outline';
import { colors, radius, space } from '../../src/theme';
import { Badge, Button, Card, ErrorBox, kindLabel, Loading } from '../../src/ui';

export default function LessonScreen() {
  const { id, enrollment } = useLocalSearchParams<{ id: string; enrollment?: string }>();
  const navigation = useNavigation();
  const { t } = useI18n();
  const lesson = useLoad(() => api.lesson(id), [id]);
  const outline = useLoad(() => (enrollment ? api.enrollment(enrollment) : Promise.resolve(null)), [enrollment, id]);

  useEffect(() => {
    if (lesson.data) navigation.setOptions({ title: kindLabel(t, lesson.data.kind) });
  }, [lesson.data, navigation, t]);

  if (lesson.loading) return <Loading />;
  if (lesson.error && !lesson.data) {
    return <ErrorBox message={lesson.error} onRetry={lesson.retry} />;
  }
  if (!lesson.data) return null;

  const l = lesson.data;
  const done = !!outline.data?.done_lesson_ids.includes(l.id);

  return (
    <ScrollView contentContainerStyle={styles.wrap} keyboardShouldPersistTaps="handled">
      <View style={{ gap: space.sm }}>
        <Badge text={kindLabel(t, l.kind)} />
        <Text style={styles.title}>{l.title}</Text>
        {done && <Badge text={t('lesson.done')} color={colors.green} />}
      </View>

      {l.kind === 'text' && <Paragraphs text={l.content} />}

      {l.kind === 'video' && (
        <>
          {!!l.content && <Paragraphs text={l.content} />}
          <Button
            title={t('lesson.openVideo')}
            onPress={() => {
              const url = l.video?.url ?? l.video_url;
              if (url) void Linking.openURL(absoluteUrl(url));
            }}
            disabled={!l.video?.url && !l.video_url}
          />
          {l.video?.type === 'file' && l.video.captions_url && (
            <Text style={styles.note}>{t('lesson.captions')}</Text>
          )}
        </>
      )}

      {l.kind === 'pdf' && (
        <>
          {!!l.content && <Paragraphs text={l.content} />}
          <Card>
            <Text style={styles.body}>{t('lesson.openPdf')}</Text>
          </Card>
        </>
      )}

      {l.kind === 'code' && (
        <>
          {!!l.content && <Paragraphs text={l.content} />}
          <Text style={styles.sectionLabel}>{t('lesson.starterCode', { lang: l.code_language })}</Text>
          <View style={styles.codeBox}>
            <Text selectable style={styles.code} accessibilityLabel={t('lesson.starterCodeA11y')}>
              {l.starter_code || t('lesson.noStarter')}
            </Text>
          </View>
          <Text style={styles.note}>{t('lesson.runOnSite')}</Text>
        </>
      )}

      {l.kind === 'quiz' && <QuizBlock lessonId={l.id} title={l.title} enrollment={enrollment} onPassed={outline.retry} />}

      {l.kind === 'devoir' && <AssignmentBlock lesson={l} enrollment={enrollment} onSubmitted={outline.retry} />}

      {(l.kind === 'text' || l.kind === 'video' || l.kind === 'pdf' || l.kind === 'code') && enrollment && (
        <CompleteBlock lessonId={l.id} title={l.title} enrollment={enrollment} done={done} onDone={outline.retry} />
      )}

      {enrollment && outline.data && (
        <Footer enrollmentId={enrollment} lessonId={l.id} modules={outline.data.modules} done={outline.data.done_lesson_ids} />
      )}
    </ScrollView>
  );
}

function Paragraphs({ text }: { text: string }) {
  const parts = text.split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);
  if (!parts.length) return null;
  return (
    <View style={{ gap: space.md }}>
      {parts.map((p, i) => (
        <Text key={i} style={styles.body}>
          {p}
        </Text>
      ))}
    </View>
  );
}

function CompleteBlock({
  lessonId,
  title,
  enrollment,
  done,
  onDone,
}: {
  lessonId: number;
  title: string;
  enrollment?: string;
  done: boolean;
  onDone: () => void;
}) {
  const { t } = useI18n();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [ok, setOk] = useState(false);
  const [queued, setQueued] = useState(false);
  const finished = done || ok;

  async function complete() {
    setBusy(true);
    setError('');
    try {
      const res = await api.complete(lessonId, 0, { enrollmentId: enrollment, label: title });
      setOk(true);
      if (res === null) setQueued(true); // hors ligne : sera envoyée au retour du réseau
      else onDone();
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  }

  if (finished) {
    return (
      <Text style={styles.success}>{queued ? t('lesson.doneQueued') : t('lesson.doneOk')}</Text>
    );
  }
  return (
    <View style={{ gap: space.sm }}>
      {!!error && <Text style={styles.error}>{error}</Text>}
      <Button title={t('lesson.markDone')} variant="green" onPress={complete} loading={busy} />
    </View>
  );
}

function QuizBlock({
  lessonId,
  title,
  enrollment,
  onPassed,
}: {
  lessonId: number;
  title: string;
  enrollment?: string;
  onPassed: () => void;
}) {
  const { t } = useI18n();
  const quiz = useLoad<Quiz>(() => api.quiz(lessonId), [lessonId]);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [result, setResult] = useState<QuizResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [queued, setQueued] = useState(false);

  // Réponses déjà en file (écran rouvert hors ligne) : on l'indique plutôt que de reproposer le quiz.
  useEffect(() => {
    void outboxList().then((l) => {
      if (l.some((a) => a.kind === 'quiz' && a.lessonId === lessonId)) setQueued(true);
    });
  }, [lessonId]);

  // Réponses mises en file hors ligne : le résultat arrive quand le réseau revient.
  useEffect(
    () =>
      onOutboxFlushed((outcomes) => {
        const mine = outcomes.find((o) => o.action.kind === 'quiz' && o.action.lessonId === lessonId);
        if (!mine) return;
        setQueued(false);
        if (mine.ok) {
          const res = mine.data as QuizResult;
          setResult(res);
          if (res.passed) onPassed();
        } else {
          setError(mine.error ?? '');
        }
      }),
    [lessonId, onPassed],
  );

  if (quiz.loading) return <Loading />;
  if (quiz.error || !quiz.data) return <ErrorBox message={quiz.error ?? t('quiz.notFound')} onRetry={quiz.retry} />;
  const q = quiz.data;
  const complete = q.questions.every((x) => answers[String(x.id)] !== undefined);

  async function submit() {
    setBusy(true);
    setError('');
    try {
      const res = await api.submitQuiz(lessonId, answers, { enrollmentId: enrollment, label: title });
      if (res === null) {
        setQueued(true); // hors ligne : corrigé au retour du réseau
      } else {
        setResult(res);
        if (res.passed) onPassed();
      }
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  }

  if (queued) {
    return (
      <Card style={{ gap: space.md, borderColor: colors.blue }}>
        <Text style={styles.body} accessibilityRole="alert">
          {t('quiz.queued')}
        </Text>
      </Card>
    );
  }

  if (result) {
    return (
      <Card style={{ gap: space.md, alignItems: 'center' }}>
        <Text style={[styles.score, { color: result.passed ? colors.green : colors.red }]}>{result.score} %</Text>
        <Text style={styles.resultTitle}>{result.passed ? t('quiz.congrats') : t('quiz.notYet')}</Text>
        <Text style={styles.muted}>{t('quiz.passMark', { mark: q.pass_mark })}</Text>
        {!result.passed && (
          <View style={{ alignSelf: 'stretch' }}>
            <Button
              title={t('quiz.retry')}
              onPress={() => {
                setResult(null);
                setAnswers({});
              }}
            />
          </View>
        )}
      </Card>
    );
  }

  return (
    <View style={{ gap: space.lg }}>
      <Text style={styles.muted}>{t('quiz.header', { title: q.title, mark: q.pass_mark })}</Text>
      {q.questions.map((question, i) => (
        <Card key={question.id} style={{ gap: space.sm }}>
          <Text style={styles.question}>
            {i + 1}. {question.text}
          </Text>
          {question.choices.map((c) => {
            const selected = answers[String(question.id)] === c.id;
            return (
              <Text
                key={c.id}
                accessibilityRole="radio"
                accessibilityState={{ selected }}
                onPress={() => setAnswers((a) => ({ ...a, [String(question.id)]: c.id }))}
                style={[styles.choice, selected && styles.choiceOn]}
              >
                {selected ? '◉  ' : '○  '}
                {c.text}
              </Text>
            );
          })}
        </Card>
      ))}
      {!!error && <Text style={styles.error}>{error}</Text>}
      <Button title={t('quiz.submit')} onPress={submit} loading={busy} disabled={!complete} />
      {!complete && <Text style={styles.note}>{t('quiz.answerAll')}</Text>}
    </View>
  );
}

function AssignmentBlock({
  lesson,
  enrollment,
  onSubmitted,
}: {
  lesson: Lesson;
  enrollment?: string;
  onSubmitted: () => void;
}) {
  const { t } = useI18n();
  const [sub, setSub] = useState<Submission | null>(lesson.submission);
  const [text, setText] = useState(lesson.submission?.text ?? '');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [sent, setSent] = useState(false);
  const [queued, setQueued] = useState(false);
  const graded = !!sub?.graded_at;

  useEffect(() => {
    void outboxList().then((l) => {
      const q = l.find((a) => a.kind === 'assignment' && a.lessonId === lesson.id);
      if (q) {
        setQueued(true);
        if (typeof q.body.text === 'string') setText(q.body.text);
      }
    });
  }, [lesson.id]);

  // Devoir mis en file hors ligne : confirmation (ou refus) quand le réseau revient.
  useEffect(
    () =>
      onOutboxFlushed((outcomes) => {
        const mine = outcomes.find((o) => o.action.kind === 'assignment' && o.action.lessonId === lesson.id);
        if (!mine) return;
        setQueued(false);
        if (mine.ok) {
          setSub(mine.data as Submission);
          setSent(true);
          onSubmitted();
        } else {
          setError(mine.error ?? '');
        }
      }),
    [lesson.id, onSubmitted],
  );

  async function submit() {
    if (!text.trim()) {
      setError(t('assign.needText'));
      return;
    }
    setBusy(true);
    setError('');
    try {
      setSent(false);
      const res = await api.submitAssignment(lesson.id, text, { enrollmentId: enrollment, label: lesson.title });
      if (res === null) {
        setQueued(true); // hors ligne : envoyé au retour du réseau
      } else {
        setQueued(false);
        setSub(res);
        setSent(true);
        onSubmitted();
      }
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <View style={{ gap: space.md }}>
      {!!lesson.content && <Paragraphs text={lesson.content} />}

      {graded && sub && (
        <Card style={{ gap: space.sm, borderColor: colors.green }}>
          <Text style={styles.sectionLabel}>{t('assign.grade')}</Text>
          <Text style={[styles.score, { color: colors.green }]}>{sub.score ?? 0} / 100</Text>
          {!!sub.feedback && (
            <>
              <Text style={styles.sectionLabel}>{t('assign.teacherComment')}</Text>
              <Text style={styles.body}>{sub.feedback}</Text>
            </>
          )}
        </Card>
      )}

      {sub && !graded && <Badge text={t('assign.submittedPending')} color={colors.blue} />}

      <Text style={styles.sectionLabel}>{t('assign.yourAnswer')}</Text>
      <TextInput
        style={[styles.input, graded && { opacity: 0.6 }]}
        value={text}
        onChangeText={setText}
        editable={!graded}
        multiline
        textAlignVertical="top"
        placeholder={t('assign.placeholder')}
        placeholderTextColor={colors.muted}
        accessibilityLabel={t('assign.yourAnswer')}
      />
      {!!error && <Text style={styles.error}>{error}</Text>}
      {queued && (
        <Text style={styles.body} accessibilityRole="alert">
          {t('assign.queued')}
        </Text>
      )}
      {sent && !error && !queued && <Text style={styles.success}>{t('assign.sent')}</Text>}
      {!graded && (
        <Button title={sub ? t('assign.update') : t('assign.send')} onPress={submit} loading={busy} />
      )}
    </View>
  );
}

function Footer({
  enrollmentId,
  lessonId,
  modules,
  done,
}: {
  enrollmentId: string;
  lessonId: number;
  modules: import('../../src/api').Module[];
  done: number[];
}) {
  const router = useRouter();
  const { t } = useI18n();
  const isDone = done.includes(lessonId);
  const next = isDone ? nextLesson(modules, done, lessonId) : null;
  return (
    <View style={{ gap: space.sm, marginTop: space.sm }}>
      {next && (
        <Button title={t('lesson.next', { title: next.title })} onPress={() => router.replace(`/lesson/${next.id}?enrollment=${enrollmentId}`)} />
      )}
      <Button title={t('lesson.backToCourse')} variant="ghost" onPress={() => router.back()} />
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { padding: space.lg, gap: space.lg, paddingBottom: 48 },
  title: { color: colors.text, fontSize: 24, fontWeight: '800' },
  body: { color: colors.text, fontSize: 16, lineHeight: 24 },
  muted: { color: colors.muted, fontSize: 14 },
  note: { color: colors.muted, fontSize: 13, fontStyle: 'italic' },
  sectionLabel: { color: colors.violet, fontSize: 13, fontWeight: '700', textTransform: 'uppercase', letterSpacing: 0.5 },
  codeBox: { backgroundColor: '#030715', borderRadius: radius.md, borderWidth: 1, borderColor: colors.border, padding: space.md },
  code: {
    color: colors.green,
    fontFamily: Platform.select({ ios: 'Menlo', android: 'monospace', default: 'ui-monospace, Menlo, Consolas, monospace' }),
    fontSize: 13,
    lineHeight: 20,
  },
  error: { color: colors.red, fontSize: 14 },
  success: { color: colors.green, fontSize: 16, fontWeight: '700', textAlign: 'center' },
  score: { fontSize: 40, fontWeight: '800' },
  resultTitle: { color: colors.text, fontSize: 18, fontWeight: '700' },
  question: { color: colors.text, fontSize: 16, fontWeight: '600', marginBottom: space.xs },
  choice: {
    color: colors.text,
    fontSize: 15,
    padding: space.md,
    borderRadius: radius.md,
    borderWidth: 1,
    borderColor: colors.border,
    overflow: 'hidden',
  },
  choiceOn: { borderColor: colors.blue, backgroundColor: colors.cardAlt },
  input: {
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: radius.md,
    color: colors.text,
    padding: space.md,
    minHeight: 160,
    fontSize: 16,
  },
});
