import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { createUser, deleteUser, getUsers, updateUserAccess } from '../api/users';
import { ConfirmDialog } from '../components/ui/ConfirmDialog';
import { DataTable } from '../components/ui/DataTable';
import type { TableColumn } from '../components/ui/DataTable';
import { SelectField, TextField } from '../components/ui/FormControls';
import { Modal } from '../components/ui/Modal';
import { useAuth } from '../context/auth-context';
import { useToast } from '../context/toast-context';
import type { UserResponse, UserRole } from '../types/auth';
import { formatDate } from '../utils/format';
import '../styles/forms.css';

type UserModal = 'create' | 'access' | null;

export function UsersPage() {
  const { user: currentUser } = useAuth();
  const { showError, showSuccess } = useToast();
  const [users, setUsers] = useState<UserResponse[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [activeModal, setActiveModal] = useState<UserModal>(null);
  const [editingUser, setEditingUser] = useState<UserResponse | null>(null);
  const [deletingUser, setDeletingUser] = useState<UserResponse | null>(null);
  const [createForm, setCreateForm] = useState({ name: '', username: '', email: '', password: '', role: 'user' as UserRole });
  const [accessForm, setAccessForm] = useState({ role: 'user' as UserRole, status: 'active' });
  const [isPending, setIsPending] = useState(false);

  const load = useCallback(async () => {
    setIsLoading(true);
    try {
      setUsers(await getUsers({ limit: 500 }));
    } catch (error) {
      showError(error);
    } finally {
      setIsLoading(false);
    }
  }, [showError]);

  useEffect(() => {
    void load();
  }, [load]);

  const handleCreate = async (event: FormEvent) => {
    event.preventDefault();
    setIsPending(true);
    try {
      const created = await createUser({
        name: createForm.name.trim() || null,
        username: createForm.username.trim(),
        email: createForm.email.trim(),
        password: createForm.password,
        role: createForm.role,
      });
      showSuccess('Пользователь создан', `Учётная запись ${created.username} добавлена в систему`);
      setActiveModal(null);
      await load();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const handleAccessUpdate = async (event: FormEvent) => {
    event.preventDefault();
    if (!editingUser) return;
    setIsPending(true);
    try {
      await updateUserAccess(editingUser.id, {
        role: accessForm.role,
        is_active: accessForm.status === 'active',
      });
      showSuccess('Доступ обновлён', `Изменения для ${editingUser.username} сохранены`);
      setActiveModal(null);
      setEditingUser(null);
      await load();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const handleDelete = async () => {
    if (!deletingUser) return;
    setIsPending(true);
    try {
      await deleteUser(deletingUser.id);
      showSuccess('Пользователь удалён');
      setDeletingUser(null);
      await load();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const columns: Array<TableColumn<UserResponse>> = [
    {
      key: 'person',
      title: 'Сотрудник',
      render: (row) => (
        <>
          <div style={{ fontWeight: 600 }}>{row.name?.trim() || row.username}</div>
          <div className="form-hint">Логин: {row.username}{row.id === currentUser?.id ? ' · это вы' : ''}</div>
        </>
      ),
    },
    { key: 'email', title: 'Электронная почта', render: (row) => row.email },
    {
      key: 'role',
      title: 'Роль в системе',
      render: (row) => (
        <span className={`role-badge ${row.role === 'admin' ? 'role-badge--admin' : 'role-badge--user'}`}>
          {row.role === 'admin' ? 'Администратор' : 'Сотрудник'}
        </span>
      ),
    },
    {
      key: 'status',
      title: 'Статус',
      render: (row) => (row.is_active ? 'Активна' : 'Заблокирована'),
    },
    { key: 'created', title: 'Дата создания', render: (row) => formatDate(row.created_at) },
    {
      key: 'actions',
      title: 'Действия',
      render: (row) => (
        <div className="table-actions">
          <button
            type="button"
            className="btn btn--secondary btn--sm"
            onClick={() => {
              setEditingUser(row);
              setAccessForm({ role: row.role, status: row.is_active ? 'active' : 'blocked' });
              setActiveModal('access');
            }}
          >
            Изменить доступ
          </button>
          <button
            type="button"
            className="btn btn--danger-soft btn--sm"
            disabled={row.id === currentUser?.id}
            title={row.id === currentUser?.id ? 'Нельзя удалить собственную учётную запись' : undefined}
            onClick={() => setDeletingUser(row)}
          >
            Удалить
          </button>
        </div>
      ),
    },
  ];

  return (
    <>
      <div className="page-header">
        <h1>Пользователи</h1>
        <p>Управление учётными записями сотрудников: создание, назначение роли, блокировка доступа и удаление.</p>
      </div>
      <div className="page-card">
        <div className="section-toolbar">
          <h2 className="section-toolbar__title">Учётные записи</h2>
          <button
            type="button"
            className="btn btn--primary"
            onClick={() => {
              setCreateForm({ name: '', username: '', email: '', password: '', role: 'user' });
              setActiveModal('create');
            }}
          >
            Добавить пользователя
          </button>
        </div>
        <DataTable columns={columns} rows={users} rowKey={(row) => row.id} isLoading={isLoading} />
      </div>

      <Modal isOpen={activeModal === 'create'} title="Новый пользователь" onClose={() => setActiveModal(null)}>
        <form onSubmit={(event) => void handleCreate(event)}>
          <TextField
            id="user-name"
            label="Отображаемое имя"
            maxLength={100}
            placeholder="Например, Мария Петрова"
            value={createForm.name}
            onChange={(e) => setCreateForm({ ...createForm, name: e.target.value })}
          />
          <div className="form-grid">
            <TextField
              id="user-username"
              label="Логин"
              required
              minLength={3}
              maxLength={30}
              pattern="[a-zA-Z0-9_-]+"
              hint="Латинские буквы, цифры, дефис и подчёркивание"
              value={createForm.username}
              onChange={(e) => setCreateForm({ ...createForm, username: e.target.value })}
            />
            <TextField
              id="user-email"
              label="Электронная почта"
              type="email"
              required
              placeholder="user@hotel.ru"
              value={createForm.email}
              onChange={(e) => setCreateForm({ ...createForm, email: e.target.value })}
            />
          </div>
          <SelectField
            id="user-role"
            label="Роль в системе"
            required
            value={createForm.role}
            onChange={(e) => setCreateForm({ ...createForm, role: e.target.value as UserRole })}
            options={[
              { value: 'user', label: 'Сотрудник — работа с бронями, заселением и отчётами' },
              { value: 'admin', label: 'Администратор — полный доступ и управление справочниками' },
            ]}
          />
          <TextField
            id="user-password"
            label="Пароль"
            type="password"
            autoComplete="new-password"
            required
            minLength={8}
            maxLength={128}
            hint="Не менее 8 символов: строчная и заглавная буквы, цифра и специальный символ"
            value={createForm.password}
            onChange={(e) => setCreateForm({ ...createForm, password: e.target.value })}
          />
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setActiveModal(null)} disabled={isPending}>
              Отмена
            </button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>
              {isPending ? 'Создание...' : 'Создать пользователя'}
            </button>
          </div>
        </form>
      </Modal>

      <Modal
        isOpen={activeModal === 'access'}
        title={`Доступ пользователя ${editingUser?.username ?? ''}`}
        onClose={() => setActiveModal(null)}
      >
        <form onSubmit={(event) => void handleAccessUpdate(event)}>
          <SelectField
            id="access-role"
            label="Роль в системе"
            required
            value={accessForm.role}
            onChange={(e) => setAccessForm({ ...accessForm, role: e.target.value as UserRole })}
            options={[
              { value: 'user', label: 'Сотрудник' },
              { value: 'admin', label: 'Администратор' },
            ]}
          />
          <SelectField
            id="access-status"
            label="Статус учётной записи"
            required
            hint={editingUser?.id === currentUser?.id ? 'Нельзя заблокировать собственную учётную запись' : undefined}
            value={accessForm.status}
            onChange={(e) => setAccessForm({ ...accessForm, status: e.target.value })}
            options={[
              { value: 'active', label: 'Активна' },
              { value: 'blocked', label: 'Заблокирована', disabled: editingUser?.id === currentUser?.id },
            ]}
          />
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setActiveModal(null)} disabled={isPending}>
              Отмена
            </button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>
              {isPending ? 'Сохранение...' : 'Сохранить изменения'}
            </button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        isOpen={deletingUser !== null}
        title="Удаление пользователя"
        message={`Удалить учётную запись ${deletingUser?.username} (${deletingUser?.email})? Войти под ней будет невозможно.`}
        confirmLabel="Удалить"
        isPending={isPending}
        onConfirm={() => void handleDelete()}
        onClose={() => setDeletingUser(null)}
      />
    </>
  );
}
