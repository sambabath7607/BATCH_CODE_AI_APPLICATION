import React from 'react';
import {
  ActivityIndicator,
  Platform,
  Pressable,
  RefreshControl,
  StyleProp,
  StyleSheet,
  Text,
  View,
  ViewStyle,
} from 'react-native';
import { Key, Lang, useI18n } from './i18n';
import { colors, radius, space } from './theme';

export function Card({ children, style }: { children: React.ReactNode; style?: StyleProp<ViewStyle> }) {
  return <View style={[styles.card, style]}>{children}</View>;
}

export function Button({
  title,
  onPress,
  variant = 'primary',
  loading,
  disabled,
}: {
  title: string;
  onPress: () => void;
  variant?: 'primary' | 'green' | 'ghost';
  loading?: boolean;
  disabled?: boolean;
}) {
  const bg = variant === 'primary' ? colors.blue : variant === 'green' ? colors.green : 'transparent';
  const fg = variant === 'green' ? '#04210f' : variant === 'primary' ? '#fff' : colors.text;
  const off = disabled || loading;
  return (
    <Pressable
      accessibilityRole="button"
      onPress={off ? undefined : onPress}
      style={({ pressed }) => [
        styles.btn,
        { backgroundColor: bg, opacity: off ? 0.5 : pressed ? 0.85 : 1 },
        variant === 'ghost' && { borderWidth: 1, borderColor: colors.border },
      ]}
    >
      {loading ? <ActivityIndicator color={fg} /> : <Text style={[styles.btnText, { color: fg }]}>{title}</Text>}
    </Pressable>
  );
}

export function ProgressBar({ percent }: { percent: number }) {
  const p = Math.max(0, Math.min(100, percent));
  return (
    <View style={styles.track} accessibilityRole="progressbar">
      <View style={[styles.fill, { width: `${p}%`, backgroundColor: p >= 100 ? colors.green : colors.blue }]} />
    </View>
  );
}

export function Badge({ text, color = colors.violet }: { text: string; color?: string }) {
  return (
    <View style={[styles.badge, { borderColor: color }]}>
      <Text style={[styles.badgeText, { color }]}>{text}</Text>
    </View>
  );
}

export function Loading() {
  return (
    <View style={styles.center}>
      <ActivityIndicator color={colors.blue} size="large" />
    </View>
  );
}

export function ErrorBox({ message, onRetry }: { message: string; onRetry?: () => void }) {
  const { t } = useI18n();
  return (
    <View style={styles.center}>
      <Text style={styles.errorText}>{message}</Text>
      {onRetry && (
        <View style={{ marginTop: space.lg, width: 180 }}>
          <Button title={t('common.retry')} onPress={onRetry} variant="ghost" />
        </View>
      )}
    </View>
  );
}

export function Empty({ text }: { text: string }) {
  return (
    <View style={styles.center}>
      <Text style={styles.muted}>{text}</Text>
    </View>
  );
}

/** Tirer pour rafraîchir (mobile). Sur le web, react-native-web n'affiche pas le contenu avec un RefreshControl. */
export function refreshControl(refreshing: boolean, onRefresh: () => void) {
  if (Platform.OS === 'web') return undefined;
  return <RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={colors.blue} colors={[colors.blue]} />;
}

/** Libellé traduit d'un type de leçon (à appeler avec le `t` de useI18n pour re-rendre au changement de langue). */
export function kindLabel(t: (k: Key) => string, kind: string): string {
  const key = `kind.${kind}` as Key;
  const label = t(key);
  return label === undefined ? kind : label;
}

/** Choix de la langue : Français / English. */
export function LanguageSwitch() {
  const { lang, setLang, t } = useI18n();
  const langs: Lang[] = ['fr', 'en'];
  return (
    <View style={{ gap: space.sm }}>
      <Text style={styles.switchLabel}>{t('lang.label')}</Text>
      <View style={{ flexDirection: 'row', gap: space.sm }}>
        {langs.map((l) => (
          <Pressable
            key={l}
            accessibilityRole="radio"
            accessibilityState={{ selected: lang === l }}
            onPress={() => setLang(l)}
            style={[styles.langBtn, lang === l && { borderColor: colors.blue, backgroundColor: colors.cardAlt }]}
          >
            <Text style={[styles.langText, lang === l && { fontWeight: '700' }]}>{t(`lang.${l}`)}</Text>
          </Pressable>
        ))}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.card,
    borderRadius: radius.lg,
    padding: space.lg,
    borderWidth: 1,
    borderColor: colors.border,
  },
  btn: {
    minHeight: 48,
    borderRadius: radius.md,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: space.lg,
  },
  btnText: { fontSize: 16, fontWeight: '700' },
  track: { height: 8, borderRadius: 4, backgroundColor: colors.bg, overflow: 'hidden' },
  fill: { height: 8, borderRadius: 4 },
  badge: { borderWidth: 1, borderRadius: 999, paddingHorizontal: 10, paddingVertical: 3, alignSelf: 'flex-start' },
  badgeText: { fontSize: 12, fontWeight: '600' },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', padding: space.xl },
  errorText: { color: colors.red, fontSize: 15, textAlign: 'center' },
  muted: { color: colors.muted, fontSize: 15, textAlign: 'center' },
  switchLabel: { color: colors.muted, fontSize: 13 },
  langBtn: {
    flex: 1,
    minHeight: 44,
    borderRadius: radius.md,
    borderWidth: 1,
    borderColor: colors.border,
    alignItems: 'center',
    justifyContent: 'center',
  },
  langText: { color: colors.text, fontSize: 15 },
});
