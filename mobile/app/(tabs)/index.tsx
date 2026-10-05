import { useRouter } from 'expo-router';
import React from 'react';
import { FlatList, Pressable, StyleSheet, Text, View } from 'react-native';
import { api, Enrollment } from '../../src/api';
import { useLoad } from '../../src/hooks';
import { colors, space } from '../../src/theme';
import { useI18n } from '../../src/i18n';
import { Badge, Card, Empty, ErrorBox, Loading, ProgressBar, refreshControl } from '../../src/ui';

export default function MyCourses() {
  const router = useRouter();
  const { t } = useI18n();
  const { data, error, loading, refreshing, reload, retry } = useLoad(async () => {
    // Récupère toutes les pages (peu d'inscriptions par élève en pratique).
    const all: Enrollment[] = [];
    let page = 1;
    for (;;) {
      const res = await api.enrollments(page);
      all.push(...res.results);
      if (!res.next || page >= 20) break;
      page += 1;
    }
    return all;
  }, []);

  if (loading) return <Loading />;
  if (error && !data) return <ErrorBox message={error} onRetry={retry} />;

  return (
    <FlatList
      data={data ?? []}
      keyExtractor={(e) => String(e.id)}
      contentContainerStyle={styles.list}
      refreshControl={refreshControl(refreshing, reload)}
      ListEmptyComponent={<Empty text={t('courses.empty')} />}
      ListHeaderComponent={error ? <Text style={styles.err}>{error}</Text> : null}
      renderItem={({ item }) => (
        <Pressable onPress={() => router.push(`/course/${item.id}`)} accessibilityRole="button">
          <Card style={{ gap: space.sm }}>
            <Text style={styles.title}>{item.course.title}</Text>
            {!!item.course.subtitle && <Text style={styles.sub}>{item.course.subtitle}</Text>}
            <Text style={styles.sub}>{item.course.instructor}</Text>
            <ProgressBar percent={item.percent} />
            <View style={styles.row}>
              <Text style={styles.percent}>{item.percent} %</Text>
              {item.completed_at ? <Badge text={t('courses.done')} color={colors.green} /> : null}
            </View>
          </Card>
        </Pressable>
      )}
      ItemSeparatorComponent={() => <View style={{ height: space.md }} />}
    />
  );
}

const styles = StyleSheet.create({
  list: { padding: space.lg, flexGrow: 1 },
  title: { color: colors.text, fontSize: 18, fontWeight: '700' },
  sub: { color: colors.muted, fontSize: 14 },
  row: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  percent: { color: colors.text, fontWeight: '600' },
  err: { color: colors.red, marginBottom: space.md },
});
