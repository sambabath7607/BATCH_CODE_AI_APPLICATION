import { useLocalSearchParams, useNavigation } from 'expo-router';
import React, { useEffect } from 'react';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { api, formatPrice } from '../../src/api';
import { useLoad } from '../../src/hooks';
import { colors, space } from '../../src/theme';
import { useI18n } from '../../src/i18n';
import { Badge, Card, ErrorBox, kindLabel, Loading } from '../../src/ui';

export default function CourseDetail() {
  const { slug } = useLocalSearchParams<{ slug: string }>();
  const navigation = useNavigation();
  const { t, tn } = useI18n();
  const { data, error, loading, retry } = useLoad(() => api.course(slug), [slug]);

  useEffect(() => {
    if (data) navigation.setOptions({ title: data.title });
  }, [data, navigation]);

  if (loading) return <Loading />;
  if (error || !data) return <ErrorBox message={error ?? t('detail.notFound')} onRetry={retry} />;

  const description = data.description.split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);

  return (
    <ScrollView contentContainerStyle={styles.wrap}>
      <View style={{ gap: space.sm }}>
        <Text style={styles.title}>{data.title}</Text>
        {!!data.subtitle && <Text style={styles.muted}>{data.subtitle}</Text>}
        <Text style={styles.muted}>
          {data.instructor} · {tn('lessons', data.lesson_count)}
        </Text>
        <View style={styles.badges}>
          <Badge text={data.level_label} />
          <Badge text={formatPrice(data.price)} color={colors.green} />
        </View>
      </View>

      <Card style={{ gap: space.sm, borderColor: colors.blue }}>
        <Text style={styles.note}>{t('detail.buyOnWeb')}</Text>
      </Card>

      {description.length > 0 && (
        <View style={{ gap: space.sm }}>
          <Text style={styles.section}>{t('detail.description')}</Text>
          {description.map((p, i) => (
            <Text key={i} style={styles.body}>
              {p}
            </Text>
          ))}
        </View>
      )}

      <View style={{ gap: space.sm }}>
        <Text style={styles.section}>{t('detail.program')}</Text>
        {data.modules.map((m) => (
          <Card key={m.id} style={{ gap: space.sm }}>
            <Text style={styles.module}>{m.title}</Text>
            {m.lessons.map((l) => (
              <View key={l.id} style={styles.lesson}>
                <Text style={styles.lessonTitle}>{l.title}</Text>
                <Text style={styles.kind}>{l.is_preview ? t('detail.preview') : ''}{kindLabel(t, l.kind)}</Text>
              </View>
            ))}
          </Card>
        ))}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  wrap: { padding: space.lg, gap: space.xl, paddingBottom: 48 },
  title: { color: colors.text, fontSize: 24, fontWeight: '800' },
  muted: { color: colors.muted, fontSize: 14 },
  badges: { flexDirection: 'row', gap: space.sm },
  note: { color: colors.text, fontSize: 15, fontWeight: '600', textAlign: 'center' },
  section: { color: colors.violet, fontSize: 13, fontWeight: '700', textTransform: 'uppercase', letterSpacing: 0.5 },
  body: { color: colors.text, fontSize: 15, lineHeight: 22 },
  module: { color: colors.text, fontSize: 16, fontWeight: '700' },
  lesson: { flexDirection: 'row', justifyContent: 'space-between', gap: space.md },
  lessonTitle: { color: colors.text, fontSize: 14, flex: 1 },
  kind: { color: colors.muted, fontSize: 12 },
});
