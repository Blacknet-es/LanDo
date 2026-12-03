import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import type { ReactNode } from 'react';

import { getDeviceLanguage, translate } from '@shared/i18n';

import { clearToken, readToken, writeToken } from './tokenStorage';

interface SessionContextValue {
  accessToken: string | null;
  storageError: string | null;
  ready: boolean;
  signIn(token: string): Promise<void>;
  signOut(): Promise<void>;
}

const SessionContext = createContext<SessionContextValue | null>(null);

export function SessionProvider({ children }: { children: ReactNode }) {
  const language = getDeviceLanguage();
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const [storageError, setStorageError] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    let active = true;
    void readToken()
      .then((token) => {
        if (!active) return;
        setAccessToken(token);
      })
      .catch(() => {
        if (!active) return;
        setStorageError(translate(language, 'session_storage_read_failed'));
      })
      .finally(() => {
        if (active) setReady(true);
      });
    return () => {
      active = false;
    };
  }, [language]);

  const signIn = useCallback(async (token: string) => {
    try {
      await writeToken(token);
    } catch (error) {
      setStorageError(translate(language, 'session_storage_failed'));
      throw error;
    }
    setAccessToken(token);
  }, [language]);

  const signOut = useCallback(async () => {
    try {
      await clearToken();
      setStorageError(null);
    } catch (error) {
      setStorageError(translate(language, 'session_storage_clear_failed'));
      throw error;
    } finally {
      setAccessToken(null);
    }
  }, [language]);

  const value = useMemo(
    () => ({ accessToken, storageError, ready, signIn, signOut }),
    [accessToken, ready, signIn, signOut, storageError],
  );
  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

export function useSession(): SessionContextValue {
  const session = useContext(SessionContext);
  if (!session) throw new Error('useSession must be used within SessionProvider');
  return session;
}
