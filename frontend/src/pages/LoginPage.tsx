import { useState } from 'react';
import type { FormEvent } from 'react';
import { Navigate, useLocation, useNavigate } from 'react-router-dom';
import { extractErrorMessage } from '../api/errors';
import { useAuth } from '../context/auth-context';
import { useToast } from '../context/toast-context';
import '../styles/auth.css';

export function LoginPage() {
  const { login, isAuthenticated, isInitializing } = useAuth();
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();
  const location = useLocation();
  const [loginValue, setLoginValue] = useState('');
  const [password, setPassword] = useState('');
  const [isPasswordVisible, setIsPasswordVisible] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const fromPath = (location.state as { from?: { pathname?: string } } | null)?.from?.pathname ?? '/';

  if (!isInitializing && isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setErrorMessage(null);

    if (!loginValue.trim()) {
      setErrorMessage('Введите логин или электронную почту');
      return;
    }
    if (!password) {
      setErrorMessage('Введите пароль');
      return;
    }

    setIsSubmitting(true);
    try {
      const profile = await login({ email_or_username: loginValue.trim(), password });
      showSuccess('Вход выполнен', `Добро пожаловать, ${profile.name?.trim() || profile.username}!`);
      navigate(fromPath, { replace: true });
    } catch (error) {
      setErrorMessage(extractErrorMessage(error));
      showError(error);
    } finally {
      setIsSubmitting(false);
    }
  };

  const fillTestCredentials = () => {
    setLoginValue('admin');
    setPassword('Admin123!');
    setErrorMessage(null);
  };

  return (
    <div className="login-page">
      <div className="page-card login-card">
        <div className="login-brand">Управление отелем</div>
        <h1 className="login-title">Гостиничная система</h1>
        <p className="login-subtitle">
          Войдите в учётную запись, чтобы работать с бронированиями, проживаниями и отчётами.
        </p>

        <form onSubmit={(event) => void handleSubmit(event)} noValidate>
          {errorMessage && (
            <div className="form-error" role="alert">
              {errorMessage}
            </div>
          )}

          <div className="form-field">
            <label className="form-label" htmlFor="login-input">
              Логин или электронная почта
            </label>
            <input
              id="login-input"
              className="form-input"
              type="text"
              autoComplete="username"
              placeholder="Например, admin или admin@hotel.ru"
              value={loginValue}
              onChange={(event) => setLoginValue(event.target.value)}
              disabled={isSubmitting}
            />
          </div>

          <div className="form-field">
            <label className="form-label" htmlFor="password-input">
              Пароль
            </label>
            <div className="password-wrapper">
              <input
                id="password-input"
                className="form-input"
                type={isPasswordVisible ? 'text' : 'password'}
                autoComplete="current-password"
                placeholder="Введите пароль"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                disabled={isSubmitting}
              />
              <button
                type="button"
                className="password-toggle"
                onClick={() => setIsPasswordVisible((visible) => !visible)}
                aria-label={isPasswordVisible ? 'Скрыть пароль' : 'Показать пароль'}
              >
                {isPasswordVisible ? 'Скрыть' : 'Показать'}
              </button>
            </div>
          </div>

          <button type="submit" className="btn btn--primary login-submit" disabled={isSubmitting}>
            {isSubmitting ? 'Выполняется вход...' : 'Войти'}
          </button>
        </form>

        <div className="login-hint">
          <p>
            Для проверки системы: логин <code>admin</code>, пароль <code>Admin123!</code> (режим администратора).
          </p>
          <button type="button" onClick={fillTestCredentials}>
            Подставить данные автоматически
          </button>
        </div>
      </div>
    </div>
  );
}
