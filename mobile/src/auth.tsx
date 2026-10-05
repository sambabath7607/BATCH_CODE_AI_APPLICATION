import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { api, loadStoredConfig, onUnauthorized, setToken, User } from './api';
import { registerForPush } from './push';

interface AuthState {
  ready: boolean;
  user: User | null;
  signIn: (username: string, password: string, code?: string) => Promise<void>;
  signOut: () => Promise<void>;
}

let pushToken: string | null = null;

const Ctx = createContext<AuthState>({
  ready: false,
  user: null,
  signIn: async () => {},
  signOut: async () => {},
});

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [ready, setReady] = useState(false);
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    onUnauthorized(() => setUser(null));
    (async () => {
      const stored = await loadStoredConfig();
      if (stored) {
        try {
          setUser(await api.me());
          void registerForPush().then((t) => {
            pushToken = t;
          });
        } catch {
          // 401 : onUnauthorized a déjà vidé la session. Autre erreur (réseau) : on reste déconnecté.
          setUser(null);
        }
      }
      setReady(true);
    })();
    return () => onUnauthorized(null);
  }, []);

  const signIn = useCallback(async (username: string, password: string, code?: string) => {
    const res = await api.login(username, password, code);
    await setToken(res.token);
    setUser(res.user);
    void registerForPush().then((t) => {
      pushToken = t;
    });
  }, []);

  const signOut = useCallback(async () => {
    try {
      if (pushToken) await api.unregisterPush(pushToken);
      await api.logout();
    } catch {
      /* le jeton est supprimé localement dans tous les cas */
    }
    await setToken(null);
    setUser(null);
  }, []);

  const value = useMemo(() => ({ ready, user, signIn, signOut }), [ready, user, signIn, signOut]);
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export const useAuth = () => useContext(Ctx);
