import { Stack, useRouter, useSegments } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import React, { useEffect } from 'react';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import * as Notifications from 'expo-notifications';
import { AuthProvider, useAuth } from '../src/auth';
import { I18nProvider, useI18n } from '../src/i18n';
import { OnlineProvider } from '../src/online';
import { routeForUrl } from '../src/push';
import { colors } from '../src/theme';
import { Loading } from '../src/ui';

function Gate() {
  const { ready, user } = useAuth();
  const { t } = useI18n();
  const segments = useSegments();
  const router = useRouter();
  const onLogin = segments[0] === 'login';

  useEffect(() => {
    if (!ready) return;
    if (!user && !onLogin) router.replace('/login');
    else if (user && onLogin) router.replace('/');
  }, [ready, user, onLogin, router]);

  // Toucher une notification ouvre l'écran concerné.
  useEffect(() => {
    if (!user) return;
    const sub = Notifications.addNotificationResponseReceivedListener((response) => {
      const target = routeForUrl(response.notification.request.content.data?.url as string | undefined);
      if (target) router.push(target as never);
    });
    return () => sub.remove();
  }, [user, router]);

  if (!ready) return <Loading />;

  return (
    <Stack
      screenOptions={{
        headerStyle: { backgroundColor: colors.bg },
        headerTintColor: colors.text,
        headerTitleStyle: { fontWeight: '700' },
        headerShadowVisible: false,
        contentStyle: { backgroundColor: colors.bg },
        headerBackTitle: t('common.back'),
      }}
    >
      <Stack.Screen name="login" options={{ headerShown: false }} />
      <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
      <Stack.Screen name="course/[id]" options={{ title: t('screen.course') }} />
      <Stack.Screen name="lesson/[id]" options={{ title: t('screen.lesson') }} />
      <Stack.Screen name="cours/[slug]" options={{ title: t('screen.courseDetail') }} />
      <Stack.Screen name="messages/[id]" options={{ title: t('screen.conversation') }} />
    </Stack>
  );
}

export default function RootLayout() {
  return (
    <SafeAreaProvider>
      <StatusBar style="light" />
      <I18nProvider>
        <AuthProvider>
          <OnlineProvider>
            <Gate />
          </OnlineProvider>
        </AuthProvider>
      </I18nProvider>
    </SafeAreaProvider>
  );
}
