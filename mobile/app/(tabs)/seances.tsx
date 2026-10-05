import React, { useState } from 'react';
import { Alert, FlatList, Linking, Platform, StyleSheet, Text, View } from 'react-native';
import { api, errorMessage, LiveSession } from '../../src/api';
import { useLoad } from '../../src/hooks';
import { colors, space } from '../../src/theme';
import { dateLocale, t as tGlobal, useI18n } from '../../src/i18n';
import { Badge, Button, Card, Empty, ErrorBox, Loading, refreshControl } from '../../src/ui';

const fmt = (iso: string) =>
  new Date(iso).toLocaleString(dateLocale(), { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });

function notify(message: string) {
  if (Platform.OS === 'web') globalThis.alert?.(message);
  else Alert.alert(tGlobal('tab.live'), message);
}

export default function Seances() {
  const { t, tn } = useI18n();
  const { data, error, loading, refreshing, reload, retry } = useLoad(() => api.live(), []);
  const [busy, setBusy] = useState<number | null>(null);

  if (loading) return <Loading />;
  if (error && !data) return <ErrorBox message={error} onRetry={retry} />;

  async function book(s: LiveSession) {
    setBusy(s.id);
    try {
      await api.bookLive(s.id);
      await reload();
    } catch (e) {
      notify(errorMessage(e));
    } finally {
      setBusy(null);
    }
  }

  return (
    <FlatList
      data={data ?? []}
      keyExtractor={(s) => String(s.id)}
      contentContainerStyle={styles.list}
      refreshControl={refreshControl(refreshing, reload)}
      ListEmptyComponent={<Empty text={t('live.empty')} />}
      ItemSeparatorComponent={() => <View style={{ height: space.md }} />}
      renderItem={({ item: s }) => (
        <Card style={{ gap: space.sm }}>
          <Text style={styles.title}>{s.title}</Text>
          <Text style={styles.sub}>
            {s.course.title} · {s.teacher}
          </Text>
          <Text style={styles.sub}>
            {fmt(s.starts_at)} · {s.duration_minutes} min
            {s.seats_left !== null ? ` · ${tn('places', s.seats_left)}` : ''}
          </Text>
          {!!s.description && <Text style={styles.sub}>{s.description}</Text>}
          <View style={{ flexDirection: 'row', gap: space.sm, alignItems: 'center' }}>
            <Badge text={s.kind === 'one' ? t('live.one') : t('live.group')} />
            {s.booked && <Badge text={t('live.booked')} color={colors.green} />}
          </View>
          {s.booked ? (
            <Button
              title={s.open ? t('live.join') : t('live.opensSoon')}
              disabled={!s.open || !s.join_url}
              onPress={() => s.join_url && Linking.openURL(s.join_url)}
            />
          ) : s.seats_left === 0 ? (
            <Text style={styles.sub}>{t('live.full')}</Text>
          ) : (
            <Button title={t('live.book')} loading={busy === s.id} onPress={() => book(s)} />
          )}
        </Card>
      )}
    />
  );
}

const styles = StyleSheet.create({
  list: { padding: space.lg, flexGrow: 1 },
  title: { color: colors.text, fontSize: 17, fontWeight: '700' },
  sub: { color: colors.muted, fontSize: 14 },
});
