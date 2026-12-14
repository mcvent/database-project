import { createContext, useContext } from 'react';
import type { ToastVariant } from '../types/api';

export interface ToastContextValue {
  showToast: (variant: ToastVariant, title: string, description?: string) => void;
  showSuccess: (title: string, description?: string) => void;
  showError: (error: unknown) => void;
  showInfo: (title: string, description?: string) => void;
}

export const ToastContext = createContext<ToastContextValue | null>(null);

export function useToast(): ToastContextValue {
  const context = useContext(ToastContext);
  if (!context) {
    throw new Error('Хук useToast должен использоваться внутри компонента ToastProvider');
  }
  return context;
}
