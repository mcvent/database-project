import { useCallback, useMemo, useRef, useState } from 'react';
import type { ReactNode } from 'react';
import { extractErrorMessage } from '../api/errors';
import type { ToastMessage, ToastVariant } from '../types/api';
import { ToastContext } from './toast-context';
import '../styles/toast.css';

const VARIANT_TITLES: Record<ToastVariant, string> = {
  success: 'Успешно',
  error: 'Ошибка',
  info: 'Сведения',
};

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<ToastMessage[]>([]);
  const counterRef = useRef(0);

  const dismissToast = useCallback((id: string) => {
    setToasts((current) => current.filter((toast) => toast.id !== id));
  }, []);

  const showToast = useCallback(
    (variant: ToastVariant, title: string, description?: string) => {
      counterRef.current += 1;
      const id = `toast-${counterRef.current}`;
      setToasts((current) => [...current.slice(-3), { id, variant, title, description }]);
      window.setTimeout(() => dismissToast(id), variant === 'error' ? 7000 : 4500);
    },
    [dismissToast],
  );

  const showSuccess = useCallback(
    (title: string, description?: string) => showToast('success', title, description),
    [showToast],
  );

  const showError = useCallback(
    (error: unknown) => showToast('error', 'Ошибка', extractErrorMessage(error)),
    [showToast],
  );

  const showInfo = useCallback(
    (title: string, description?: string) => showToast('info', title, description),
    [showToast],
  );

  const value = useMemo(
    () => ({ showToast, showSuccess, showError, showInfo }),
    [showToast, showSuccess, showError, showInfo],
  );

  return (
    <ToastContext.Provider value={value}>
      {children}
      <div className="toast-container" role="region" aria-label="Уведомления">
        {toasts.map((toast) => (
          <div
            key={toast.id}
            className={`toast toast--${toast.variant}`}
            role={toast.variant === 'error' ? 'alert' : 'status'}
          >
            <div className="toast__content">
              <strong className="toast__title">{toast.title || VARIANT_TITLES[toast.variant]}</strong>
              {toast.description && <p className="toast__description">{toast.description}</p>}
            </div>
            <button
              type="button"
              className="toast__close"
              onClick={() => dismissToast(toast.id)}
              aria-label="Закрыть уведомление"
            >
              ×
            </button>
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
}
