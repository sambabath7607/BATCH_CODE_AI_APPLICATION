import React, { useState } from 'react';
import {
  Image,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { ApiError, errorMessage, getApiUrl, getDefaultApiUrl, setApiUrl } from '../src/api';
import { useAuth } from '../src/auth';
import { colors, radius, space } from '../src/theme';
import { useI18n } from '../src/i18n';
import { Button, Card, LanguageSwitch } from '../src/ui';

export default function Login() {
  const { signIn } = useAuth();
  const { t } = useI18n();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [code, setCode] = useState('');
  const [needCode, setNeedCode] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [advanced, setAdvanced] = useState(false);
  const [server, setServer] = useState(getApiUrl());

  async function submit() {
    if (!username.trim() || !password) {
      setError(t('login.needCredentials'));
      return;
    }
    if (needCode && code.trim().length < 6) {
      setError(t('login.needCode'));
      return;
    }
    setBusy(true);
    setError('');
    try {
      if (advanced) await setApiUrl(server);
      await signIn(username.trim(), password, needCode ? code.trim() : undefined);
    } catch (e) {
      if (e instanceof ApiError && e.data.two_factor_required) {
        setNeedCode(true);
        setError(needCode ? e.message : '');
      } else {
        setError(errorMessage(e));
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <SafeAreaView style={styles.root}>
      <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined} style={{ flex: 1 }}>
        <ScrollView contentContainerStyle={styles.scroll} keyboardShouldPersistTaps="handled">
          <Image source={require('../assets/icon.png')} style={styles.logo} />
          <Text style={styles.title}>Batch Code IA</Text>
          <Text style={styles.subtitle}>{t('login.subtitle')}</Text>

          <Card style={{ gap: space.md }}>
            {!needCode ? (
              <>
                <Text style={styles.label}>{t('login.username')}</Text>
                <TextInput
                  style={styles.input}
                  value={username}
                  onChangeText={setUsername}
                  autoCapitalize="none"
                  autoCorrect={false}
                  autoComplete="username"
                  placeholder={t('login.usernamePlaceholder')}
                  placeholderTextColor={colors.muted}
                  accessibilityLabel={t('login.username')}
                />
                <Text style={styles.label}>{t('login.password')}</Text>
                <TextInput
                  style={styles.input}
                  value={password}
                  onChangeText={setPassword}
                  secureTextEntry
                  autoComplete="password"
                  placeholder={t('login.passwordPlaceholder')}
                  placeholderTextColor={colors.muted}
                  accessibilityLabel={t('login.password')}
                  onSubmitEditing={submit}
                />
              </>
            ) : (
              <>
                <Text style={styles.label}>{t('login.codeLabel')}</Text>
                <Text style={styles.hint}>{t('login.codeHint')}</Text>
                <TextInput
                  style={[styles.input, styles.code]}
                  value={code}
                  onChangeText={(t) => setCode(t.replace(/\D/g, '').slice(0, 6))}
                  keyboardType="number-pad"
                  autoComplete="one-time-code"
                  maxLength={6}
                  placeholder="000000"
                  placeholderTextColor={colors.muted}
                  accessibilityLabel={t('login.codeA11y')}
                  onSubmitEditing={submit}
                  autoFocus
                />
              </>
            )}

            {!!error && <Text style={styles.error}>{error}</Text>}

            <Button title={needCode ? t('login.submitCode') : t('login.submit')} onPress={submit} loading={busy} />
            {needCode && (
              <Button
                title={t('common.back')}
                variant="ghost"
                onPress={() => {
                  setNeedCode(false);
                  setCode('');
                  setError('');
                }}
              />
            )}
          </Card>

          <Card>
            <LanguageSwitch />
          </Card>

          <Pressable onPress={() => setAdvanced((v) => !v)} style={styles.advToggle} accessibilityRole="button">
            <Text style={styles.advText}>{advanced ? t('login.advancedHide') : t('login.advancedShow')}</Text>
          </Pressable>
          {advanced && (
            <Card style={{ gap: space.sm }}>
              <Text style={styles.label}>{t('login.server')}</Text>
              <TextInput
                style={styles.input}
                value={server}
                onChangeText={setServer}
                autoCapitalize="none"
                autoCorrect={false}
                keyboardType="url"
                placeholder={getDefaultApiUrl()}
                placeholderTextColor={colors.muted}
                accessibilityLabel={t('login.server')}
              />
              <Text style={styles.hint}>{t('login.serverHint', { url: getDefaultApiUrl() })}</Text>
            </Card>
          )}
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: colors.bg },
  scroll: { padding: space.xl, gap: space.lg, flexGrow: 1, justifyContent: 'center', maxWidth: 480, width: '100%', alignSelf: 'center' },
  logo: { width: 72, height: 72, borderRadius: 16, alignSelf: 'center' },
  title: { color: colors.text, fontSize: 28, fontWeight: '800', textAlign: 'center' },
  subtitle: { color: colors.muted, fontSize: 15, textAlign: 'center', marginBottom: space.sm },
  label: { color: colors.text, fontSize: 14, fontWeight: '600' },
  hint: { color: colors.muted, fontSize: 13 },
  input: {
    backgroundColor: colors.bg,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: radius.md,
    color: colors.text,
    paddingHorizontal: space.md,
    minHeight: 48,
    fontSize: 16,
  },
  code: { textAlign: 'center', fontSize: 26, letterSpacing: 8 },
  error: { color: colors.red, fontSize: 14 },
  advToggle: { alignItems: 'center', padding: space.sm },
  advText: { color: colors.muted, fontSize: 13, textDecorationLine: 'underline' },
});
