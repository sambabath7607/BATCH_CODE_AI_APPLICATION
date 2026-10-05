import { useFocusEffect, useRouter } from 'expo-router';
import React, { useCallback, useRef } from 'react';
import { FlatList, Pressable, StyleSheet, Text, View } from 'react-native';
import { api } from '../../src/api';
import { useLoad } from '../../src/hooks';
import { colors, space } from '../../src/theme';
import { useI18n } from '../../src/i18n';
import { Card, Empty, ErrorBox, Loading, refreshControl } from '../../src/ui';

export default function Messages() {
  const router = useRouter();
  const { t } = useI18n();
  const { data, error, loading, refreshing, reload, retry } = useLoad(() => api.conversations(), []);
  const first = useRef(true);
  useFocusEffect(
    useCallback(() => {
      if (first.current) first.current = false;
      else reload();
      // eslint-disable-next-line react-hooks/exhaustive-deps
    }, []),
  );

  if (loading) return <Loading />;
  if (error && !data) return <ErrorBox message={error} onRetry={retry} />;

  return (
    <FlatList
      data={data ?? []}
      keyExtractor={(c) => String(c.id)}
      contentContainerStyle={styles.list}
      refreshControl={refreshControl(refreshing, reload)}
      ListEmptyComponent={<Empty text={t('messages.empty')} />}
      ItemSeparatorComponent={() => <View style={{ height: space.md }} />}
      renderItem={({ item: c }) => (
        <Pressable onPress={() => router.push(`/messages/${c.id}`)} accessibilityRole="button">
          <Card style={{ gap: 4 }}>
            <View style={styles.row}>
              <Text style={styles.title}>{c.other.name}</Text>
              {c.unread > 0 && <Text style={styles.unread}>{c.unread}</Text>}
            </View>
            <Text style={styles.sub}>{c.course.title}</Text>
            <Text style={styles.sub} numberOfLines={1}>
              {c.last || '—'}
            </Text>
          </Card>
        </Pressable>
      )}
    />
  );
}

const styles = StyleSheet.create({
  list: { padding: space.lg, flexGrow: 1 },
  row: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  title: { color: colors.text, fontSize: 17, fontWeight: '700' },
  sub: { color: colors.muted, fontSize: 14 },
  unread: { backgroundColor: colors.blue, color: '#fff', borderRadius: 999, paddingHorizontal: 8, fontWeight: '700', overflow: 'hidden' },
});
