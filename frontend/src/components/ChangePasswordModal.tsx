import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { changePassword } from '../api/auth';
import { extractErrorMessage } from '../api/errors';
import { useToast } from '../context/toast-context';
import { TextField } from './ui/FormControls';
import { Modal } from './ui/Modal';

interface ChangePasswordModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export function ChangePasswordModal({ isOpen, onClose }: ChangePasswordModalProps) {
  const { showSuccess } = useToast();
  const [form, setForm] = useState({ oldPassword: '', newPassword: '', repeatPassword: '' });
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isPending, setIsPending] = useState(false);

  useEffect(() => {
    if (isOpen) {
      setForm({ oldPassword: '', newPassword: '', repeatPassword: '' });
      setErrorMessage(null);
    }
  }, [isOpen]);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setErrorMessage(null);

    if (form.newPassword !== form.repeatPassword) {
      setErrorMessage('Новый пароль и его подтверждение не совпадают');
      return;
    }

    setIsPending(true);
    try {
      await changePassword({ old_password: form.oldPassword, new_password: form.newPassword });
      showSuccess('Пароль изменён', 'Используйте новый пароль при следующем входе в систему');
      onClose();
    } catch (error) {
      setErrorMessage(extractErrorMessage(error));
    } finally {
      setIsPending(false);
    }
  };

  return (
    <Modal isOpen={isOpen} title="Смена пароля" onClose={onClose}>
      <form onSubmit={(event) => void handleSubmit(event)}>
        {errorMessage && (
          <div className="form-error" role="alert">
            {errorMessage}
          </div>
        )}
        <TextField
          id="current-password"
          label="Текущий пароль"
          type="password"
          autoComplete="current-password"
          required
          value={form.oldPassword}
          onChange={(e) => setForm({ ...form, oldPassword: e.target.value })}
        />
        <TextField
          id="new-password"
          label="Новый пароль"
          type="password"
          autoComplete="new-password"
          required
          minLength={8}
          maxLength={128}
          hint="Не менее 8 символов: строчная и заглавная буквы, цифра и специальный символ"
          value={form.newPassword}
          onChange={(e) => setForm({ ...form, newPassword: e.target.value })}
        />
        <TextField
          id="repeat-password"
          label="Повторите новый пароль"
          type="password"
          autoComplete="new-password"
          required
          value={form.repeatPassword}
          onChange={(e) => setForm({ ...form, repeatPassword: e.target.value })}
        />
        <div className="modal-actions">
          <button type="button" className="btn btn--secondary" onClick={onClose} disabled={isPending}>
            Отмена
          </button>
          <button type="submit" className="btn btn--primary" disabled={isPending}>
            {isPending ? 'Сохранение...' : 'Изменить пароль'}
          </button>
        </div>
      </form>
    </Modal>
  );
}
