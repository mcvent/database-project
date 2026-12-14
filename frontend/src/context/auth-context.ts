import { createContext, useContext } from 'react';
import type { LoginRequest, UserResponse } from '../types/auth';

export interface AuthContextValue {
  user: UserResponse | null;
  isInitializing: boolean;
  isAuthenticated: boolean;
  login: (credentials: LoginRequest) => Promise<UserResponse>;
  logout: () => Promise<void>;
}

export const AuthContext = createContext<AuthContextValue | null>(null);

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('Хук useAuth должен использоваться внутри компонента AuthProvider');
  }
  return context;
}
