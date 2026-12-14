import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { createClient, deleteClient, getClients, updateClient } from '../api/stays';
import { ConfirmDialog } from '../components/ui/ConfirmDialog';
import { DataTable } from '../components/ui/DataTable';
import type { TableColumn } from '../components/ui/DataTable';
import { TextField } from '../components/ui/FormControls';
import { Modal } from '../components/ui/Modal';
import { useAuth } from '../context/auth-context';
import { useToast } from '../context/toast-context';
import type { Client } from '../types/stay';
import { formatDate } from '../utils/format';
import '../styles/forms.css';

export function ClientsPage() {
  const { user } = useAuth();
  const { showError, showSuccess } = useToast();
  const isAdmin = user?.role === 'admin';
  const [clients, setClients] = useState<Client[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [editing, setEditing] = useState<Client | 'new' | null>(null);
  const [deleting, setDeleting] = useState<Client | null>(null);
  const [form, setForm] = useState({ full_name: '', phone: '', passport: '', email: '', birth_date: '' });
  const [isPending, setIsPending] = useState(false);

  const load = useCallback(async () => {
    setIsLoading(true);
    try {
      setClients(await getClients({ limit: 500 }));
    } catch (error) {
      showError(error);
    } finally {
      setIsLoading(false);
    }
  }, [showError]);

  useEffect(() => {
    void load();
  }, [load]);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setIsPending(true);
    try {
      const payload = {
        full_name: form.full_name.trim(),
        phone: form.phone.trim() || null,
        passport: form.passport.trim() || null,
        email: form.email.trim() || null,
        birth_date: form.birth_date || null,
      };
      if (editing === 'new') {
        await createClient(payload);
        showSuccess('Клиент добавлен');
      } else if (editing) {
        await updateClient(editing.id, payload);
        showSuccess('Данные клиента обновлены');
      }
      setEditing(null);
      await load();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const handleDelete = async () => {
    if (!deleting) return;
    setIsPending(true);
    try {
      await deleteClient(deleting.id);
      showSuccess('Клиент удалён');
      setDeleting(null);
      await load();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const columns: Array<TableColumn<Client>> = [
    { key: 'id', title: 'Код', render: (row) => row.id },
    { key: 'name', title: 'ФИО клиента', render: (row) => row.full_name },
    { key: 'passport', title: 'Паспорт', render: (row) => row.passport ?? '—' },
    { key: 'phone', title: 'Телефон', render: (row) => row.phone ?? '—' },
    { key: 'email', title: 'Электронная почта', render: (row) => row.email ?? '—' },
    { key: 'birth', title: 'Дата рождения', render: (row) => formatDate(row.birth_date) },
    ...(isAdmin
      ? [
          {
            key: 'actions',
            title: 'Действия',
            render: (row: Client) => (
              <div className="table-actions">
                <button
                  type="button"
                  className="btn btn--secondary btn--sm"
                  onClick={() => {
                    setForm({
                      full_name: row.full_name,
                      phone: row.phone ?? '',
                      passport: row.passport ?? '',
                      email: row.email ?? '',
                      birth_date: row.birth_date ?? '',
                    });
                    setEditing(row);
                  }}
                >
                  Редактировать
                </button>
                <button type="button" className="btn btn--danger-soft btn--sm" onClick={() => setDeleting(row)}>
                  Удалить
                </button>
              </div>
            ),
          },
        ]
      : []),
  ];

  return (
    <>
      <div className="page-header">
        <h1>Клиенты</h1>
        <p>База гостей гостиничного комплекса. Паспортные данные используются при оформлении брони через представление.</p>
      </div>
      <div className="page-card">
        <div className="section-toolbar">
          <h2 className="section-toolbar__title">Список клиентов</h2>
          {isAdmin && (
            <button
              type="button"
              className="btn btn--primary"
              onClick={() => {
                setForm({ full_name: '', phone: '', passport: '', email: '', birth_date: '' });
                setEditing('new');
              }}
            >
              Добавить клиента
            </button>
          )}
        </div>
        <DataTable columns={columns} rows={clients} rowKey={(row) => row.id} isLoading={isLoading} />
      </div>

      <Modal isOpen={editing !== null} title={editing === 'new' ? 'Новый клиент' : 'Редактирование карточки клиента'} onClose={() => setEditing(null)}>
        <form onSubmit={(event) => void handleSubmit(event)}>
          <TextField id="client-name" label="ФИО клиента" required maxLength={255} value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
          <div className="form-grid">
            <TextField id="client-passport" label="Серия и номер паспорта" maxLength={50} placeholder="Например, 4515 123789" value={form.passport} onChange={(e) => setForm({ ...form, passport: e.target.value })} />
            <TextField id="client-phone" label="Контактный телефон" maxLength={50} placeholder="+7-900-000-00-00" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
            <TextField id="client-email" label="Электронная почта" type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
            <TextField id="client-birth" label="Дата рождения" type="date" value={form.birth_date} onChange={(e) => setForm({ ...form, birth_date: e.target.value })} />
          </div>
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setEditing(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Сохранение...' : 'Сохранить'}</button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        isOpen={deleting !== null}
        title="Удаление клиента"
        message={`Удалить клиента ${deleting?.full_name}? Клиента с активным проживанием удалить нельзя.`}
        confirmLabel="Удалить"
        isPending={isPending}
        onConfirm={() => void handleDelete()}
        onClose={() => setDeleting(null)}
      />
    </>
  );
}
