import Constants from 'expo-constants';
import * as Device from 'expo-device';
import * as Notifications from 'expo-notifications';
import { Platform } from 'react-native';
import { api } from './api';

Notifications.setNotificationHandler({
  handleNotification: async () => ({
    shouldShowBanner: true,
    shouldShowList: true,
    shouldPlaySound: false,
    shouldSetBadge: false,
  }),
});

/**
 * Demande l'autorisation et enregistre l'appareil auprès du serveur.
 * Ne fait rien (sans erreur) sur le web, sur simulateur ou si l'identifiant de projet Expo (EAS) n'est pas réglé.
 */
export async function registerForPush(): Promise<string | null> {
  if (Platform.OS === 'web' || !Device.isDevice) return null;
  try {
    if (Platform.OS === 'android') {
      await Notifications.setNotificationChannelAsync('default', {
        name: 'Batch Code IA',
        importance: Notifications.AndroidImportance.DEFAULT,
      });
    }
    const current = await Notifications.getPermissionsAsync();
    let status = current.status;
    if (status !== 'granted') status = (await Notifications.requestPermissionsAsync()).status;
    if (status !== 'granted') return null;
    const projectId = (Constants.expoConfig?.extra as { eas?: { projectId?: string } } | undefined)?.eas?.projectId;
    if (!projectId) return null;
    const { data } = await Notifications.getExpoPushTokenAsync({ projectId });
    await api.registerPush(data, Platform.OS);
    return data;
  } catch {
    return null;
  }
}

/** Convertit une adresse du site (/messages/5/, /seances/…) en écran de l'application. */
export function routeForUrl(url: string | undefined): string | null {
  if (!url) return null;
  const msg = url.match(/^\/messages\/(\d+)\/?$/);
  if (msg) return `/messages/${msg[1]}`;
  if (url.startsWith('/seances')) return '/seances';
  if (url.startsWith('/messages')) return '/messages';
  return null;
}
