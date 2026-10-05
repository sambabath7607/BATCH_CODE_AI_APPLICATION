import { useRouter } from 'expo-router';
import React, { useEffect, useState } from 'react';
import { ActivityIndicator, FlatList, Pressable, StyleSheet, Text, TextInput, View } from 'react-native';
import { api, Course, errorMessage, formatPrice } from '../../src/api';
import { colors, radius, space } from '../../src/theme';
import { useI18n } from '../../src/i18n';
import { Badge, Card, Empty, ErrorBox, Loading, refreshControl } from '../../src/ui';

export default function Catalogue() {
  const router = useRouter();
  const { t, tn } = useI18n();
  const [input, setInput] = useState('');
  const [q, setQ] = useState('');
  const [items, setItems] = useState<Course[]>([]);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(false);
  const [loading, setLoading] = useState(true);
  const [more, setMore] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');
  const [tick, setTick] = useState(0);

  // Délai de saisie avant de lancer la recherche.
  useEffect(() => {
    const t = setTimeout(() => setQ(input.trim()), 350);
    return () => clearTimeout(t);
  }, [input]);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const res = await api.courses(q, 1);
        if (cancelled) return;
        setItems(res.results);
        setPage(1);
        setHasMore(!!res.next);
        setError('');
      } catch (e) {
        if (!cancelled) setError(errorMessage(e));
      } finally {
        if (!cancelled) {
          setLoading(false);
          setRefreshing(false);
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [q, tick]);

  async function loadMore() {
    if (!hasMore || more) return;
    setMore(true);
    try {
      const res = await api.courses(q, page + 1);
      setItems((cur) => [...cur, ...res.results]);
      setPage(page + 1);
      setHasMore(!!res.next);
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setMore(false);
    }
  }

  return (
    <View style={{ flex: 1 }}>
      <View style={styles.searchWrap}>
        <TextInput
          style={styles.search}
          value={input}
          onChangeText={setInput}
          placeholder={t('catalogue.search')}
          placeholderTextColor={colors.muted}
          autoCapitalize="none"
          autoCorrect={false}
          returnKeyType="search"
          accessibilityLabel={t('catalogue.search')}
        />
      </View>
      {loading ? (
        <Loading />
      ) : error && !items.length ? (
        <ErrorBox message={error} onRetry={() => setTick((t) => t + 1)} />
      ) : (
        <FlatList
          data={items}
          keyExtractor={(c) => String(c.id)}
          contentContainerStyle={styles.list}
          refreshControl={refreshControl(refreshing, () => {
            setRefreshing(true);
            setTick((t) => t + 1);
          })}
          onEndReached={loadMore}
          onEndReachedThreshold={0.4}
          ListEmptyComponent={<Empty text={q ? t('catalogue.noMatch') : t('catalogue.none')} />}
          ListFooterComponent={more ? <ActivityIndicator color={colors.blue} style={{ margin: space.lg }} /> : null}
          ItemSeparatorComponent={() => <View style={{ height: space.md }} />}
          renderItem={({ item }) => (
            <Pressable onPress={() => router.push(`/cours/${item.slug}`)} accessibilityRole="button">
              <Card style={{ gap: space.sm }}>
                <View style={styles.row}>
                  <Text style={styles.title}>{item.title}</Text>
                  <Text style={styles.price}>{formatPrice(item.price)}</Text>
                </View>
                {!!item.subtitle && <Text style={styles.sub}>{item.subtitle}</Text>}
                <Text style={styles.sub}>
                  {item.instructor} · {tn('lessons', item.lesson_count)}
                </Text>
                <Badge text={item.level_label} />
              </Card>
            </Pressable>
          )}
        />
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  searchWrap: { paddingHorizontal: space.lg, paddingBottom: space.sm },
  search: {
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: radius.md,
    color: colors.text,
    paddingHorizontal: space.md,
    minHeight: 46,
    fontSize: 16,
  },
  list: { padding: space.lg, paddingTop: space.sm, flexGrow: 1 },
  row: { flexDirection: 'row', justifyContent: 'space-between', gap: space.md },
  title: { color: colors.text, fontSize: 17, fontWeight: '700', flex: 1 },
  price: { color: colors.green, fontWeight: '700' },
  sub: { color: colors.muted, fontSize: 14 },
});
