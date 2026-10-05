import React, { useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { useAuth } from '../../src/auth';
import { getApiUrl } from '../../src/api';
import { colors, space } from '../../src/theme';
import { Key, useI18n } from '../../src/i18n';
import { Button, Card, LanguageSwitch } from '../../src/ui';

const roleKeys: Record<string, Key> = { student: 'role.student', instructor: 'role.instructor', admin: 'role.admin' };

export default function Profil() {
  const { user, signOut } = useAuth();
  const { t } = useI18n();
  const [busy, setBusy] = useState(false);

  return (
    <View style={styles.wrap}>
      <Card style={{ gap: space.sm }}>
        <Text style={styles.label}>{t('profile.username')}</Text>
        <Text style={styles.value}>{user?.username}</Text>
        {!!user?.first_name && (
          <>
            <Text style={styles.label}>{t('profile.firstName')}</Text>
            <Text style={styles.value}>{user.first_name}</Text>
          </>
        )}
        <Text style={styles.label}>{t('profile.role')}</Text>
        <Text style={styles.value}>{roleKeys[user?.role ?? ''] ? t(roleKeys[user?.role ?? '']) : user?.role}</Text>
      </Card>
      <Card>
        <LanguageSwitch />
      </Card>
      <Button
        title={t('profile.logout')}
        variant="ghost"
        loading={busy}
        onPress={async () => {
          setBusy(true);
          await signOut();
        }}
      />
      <Text style={styles.server}>{t('profile.server', { url: getApiUrl() })}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { padding: space.lg, gap: space.lg },
  label: { color: colors.muted, fontSize: 13 },
  value: { color: colors.text, fontSize: 17, fontWeight: '600', marginBottom: space.sm },
  server: { color: colors.muted, fontSize: 12, textAlign: 'center' },
});
