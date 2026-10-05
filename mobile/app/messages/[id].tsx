import { useLocalSearchParams, useNavigation } from 'expo-router';
import React, { useEffect, useRef, useState } from 'react';
import { FlatList, KeyboardAvoidingView, Platform, StyleSheet, Text, TextInput, View } from 'react-native';
import { api, errorMessage } from '../../src/api';
import { useLoad } from '../../src/hooks';
import { useI18n } from '../../src/i18n';
import { colors, radius, space } from '../../src/theme';
import { Button, ErrorBox, Loading } from '../../src/ui';

export default function Thread() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const navigation = useNavigation();
  const { t, locale } = useI18n();
  const { data, error, loading, reload, retry } = useLoad(() => api.conversation(id), [id]);
  const [text, setText] = useState('');
  const [sending, setSending] = useState(false);
  const [problem, setProblem] = useState('');
  const list = useRef<FlatList>(null);

  useEffect(() => {
    if (data) navigation.setOptions({ title: data.conversation.other.name });
  }, [data, navigation]);

  // Nouveaux messages : actualisation toutes les 15 secondes tant que l'écran est ouvert.
  useEffect(() => {
    const t = setInterval(() => void reload(), 15000);
    return () => clearInterval(t);
  }, [reload]);

  if (loading) return <Loading />;
  if (error && !data) return <ErrorBox message={error} onRetry={retry} />;
  if (!data) return null;

  async function send() {
    const body = text.trim();
    if (!body) return;
    setSending(true);
    setProblem('');
    try {
      await api.sendMessage(id, body);
      setText('');
      await reload();
      list.current?.scrollToEnd({ animated: true });
    } catch (e) {
      setProblem(errorMessage(e));
    } finally {
      setSending(false);
    }
  }

  const mine = data.conversation.other.id;
  return (
    <KeyboardAvoidingView style={{ flex: 1 }} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <FlatList
        ref={list}
        data={data.messages}
        keyExtractor={(m) => String(m.id)}
        contentContainerStyle={styles.list}
        onContentSizeChange={() => list.current?.scrollToEnd({ animated: false })}
        ListEmptyComponent={<Text style={styles.empty}>{t('thread.first')}</Text>}
        ItemSeparatorComponent={() => <View style={{ height: space.sm }} />}
        renderItem={({ item: m }) => {
          const fromMe = m.sender_id !== mine;
          return (
            <View style={[styles.bubble, fromMe ? styles.me : styles.them]}>
              <Text style={styles.body}>{m.body}</Text>
              <Text style={styles.time}>{new Date(m.created_at).toLocaleString(locale, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })}</Text>
            </View>
          );
        }}
      />
      {data.open ? (
        <View style={styles.composer}>
          {!!problem && <Text style={styles.error}>{problem}</Text>}
          <TextInput
            style={styles.input}
            value={text}
            onChangeText={setText}
            placeholder={t('thread.placeholder')}
            placeholderTextColor={colors.muted}
            multiline
            maxLength={2000}
            accessibilityLabel={t('thread.placeholder')}
          />
          <Button title={t('thread.send')} onPress={send} loading={sending} disabled={!text.trim()} />
        </View>
      ) : (
        <Text style={styles.closed}>{t('thread.closed')}</Text>
      )}
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  list: { padding: space.lg, flexGrow: 1 },
  empty: { color: colors.muted, textAlign: 'center', marginTop: space.xl },
  bubble: { maxWidth: '85%', borderRadius: radius.md, padding: space.md, gap: 4 },
  me: { alignSelf: 'flex-end', backgroundColor: colors.blue },
  them: { alignSelf: 'flex-start', backgroundColor: colors.card, borderWidth: 1, borderColor: colors.border },
  body: { color: colors.text, fontSize: 15 },
  time: { color: colors.text, opacity: 0.6, fontSize: 11 },
  composer: { padding: space.md, gap: space.sm, borderTopWidth: 1, borderTopColor: colors.border },
  input: {
    backgroundColor: colors.card, borderColor: colors.border, borderWidth: 1, borderRadius: radius.md,
    color: colors.text, padding: space.md, minHeight: 46, maxHeight: 120, fontSize: 16,
  },
  error: { color: colors.red, fontSize: 13 },
  closed: { color: colors.muted, textAlign: 'center', padding: space.lg },
});
