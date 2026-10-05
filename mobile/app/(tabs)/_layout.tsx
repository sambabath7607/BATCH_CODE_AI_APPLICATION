import { Tabs } from 'expo-router';
import React from 'react';
import { ColorValue, Text } from 'react-native';
import { useI18n } from '../../src/i18n';
import { colors } from '../../src/theme';

const icon = (glyph: string) =>
  function TabIcon({ color }: { color: ColorValue }) {
    return <Text style={{ color, fontSize: 18 }}>{glyph}</Text>;
  };

export default function TabsLayout() {
  const { t } = useI18n();
  return (
    <Tabs
      screenOptions={{
        headerStyle: { backgroundColor: colors.bg },
        headerTintColor: colors.text,
        headerShadowVisible: false,
        headerTitleStyle: { fontWeight: '700' },
        sceneStyle: { backgroundColor: colors.bg },
        tabBarStyle: { backgroundColor: colors.card, borderTopColor: colors.border },
        tabBarActiveTintColor: colors.blue,
        tabBarInactiveTintColor: colors.muted,
      }}
    >
      <Tabs.Screen name="index" options={{ title: t('tab.courses'), tabBarIcon: icon('▶') }} />
      <Tabs.Screen name="catalogue" options={{ title: t('tab.catalogue'), tabBarIcon: icon('☰') }} />
      <Tabs.Screen name="seances" options={{ title: t('tab.live'), tabBarIcon: icon('◷') }} />
      <Tabs.Screen name="messages" options={{ title: t('tab.messages'), tabBarIcon: icon('✉') }} />
      <Tabs.Screen name="profil" options={{ title: t('tab.profile'), tabBarIcon: icon('●') }} />
    </Tabs>
  );
}
