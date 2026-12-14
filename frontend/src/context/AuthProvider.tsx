import { useCallback, useEffect, useMemo, useState } from 'react';
import type { ReactNode } from 'react';
import { getCurrentUser, login as loginRequest, logout as logoutRequest } from '../api/auth';
import { tokenStorage } from '../api/tokenStorage';
import type { LoginRequest, UserResponse } from '../types/auth';
import { AuthContext } from './auth-context';
import { useToast } from './toast-context';

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<UserResponse | null>(null);
  const [isInitializing, setIsInitializing] = useState(true);
  const { showInfo } = useToast();

  const clearSession = useCallback(() => {
    tokenStorage.clear();
    setUser(null);
  }, []);

  useEffect(() => {
    const handleSessionExpired = () => {
      setUser((current) => {
        if (current) {
          showInfo('Сессия завершена', 'Войдите в систему повторно для продолжения работы');
        }
        return null;
      });
    };
    window.addEventListener('auth:session-expired', handleSessionExpired);
    return () => window.removeEventListener('auth:session-expired', handleSessionExpired);
  }, [showInfo]);

  useEffect(() => {
    let isMounted = true;

    async function restoreSession() {
      if (!tokenStorage.getAccessToken() && !tokenStorage.getRefreshToken()) {
        setIsInitializing(false);
        return;
      }
      try {
        const profile = await getCurrentUser();
        if (isMounted) {
          setUser(profile);
        }
      } catch {
        if (isMounted) {
          clearSession();
        }
      } finally {
        if (isMounted) {
          setIsInitializing(false);
        }
      }
    }

    void restoreSession();
    return () => {
      isMounted = false;
    };
  }, [clearSession]);

  const login = useCallback(async (credentials: LoginRequest): Promise<UserResponse> => {
    const tokens = await loginRequest(credentials);
    tokenStorage.save(tokens);
    try {
      const profile = await getCurrentUser();
      setUser(profile);
      return profile;
    } catch (error) {
      tokenStorage.clear();
      throw error;
    }
  }, []);

  const logout = useCallback(async () => {
    const refreshToken = tokenStorage.getRefreshToken();
    try {
      if (refreshToken) {
        await logoutRequest(refreshToken);
      }
    } catch {
      // Даже если сервер недоступен, локальная сессия должна быть завершена
    } finally {
      clearSession();
    }
  }, [clearSession]);

  const value = useMemo(
    () => ({
      user,
      isInitializing,
      isAuthenticated: user !== null,
      login,
      logout,
    }),
    [user, isInitializing, login, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
