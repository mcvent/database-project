import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { createService, deleteService, getServices, updateService } from '../../api/dictionaries';
import { ConfirmDialog } from '../../components/ui/ConfirmDialog';
import { DataTable } from '../../components/ui/DataTable';
import type { TableColumn } from '../../components/ui/DataTable';
import { TextField } from '../../components/ui/FormControls';
import { Modal } from '../../components/ui/Modal';
import { useToast } from '../../context/toast-context';
import type { Service } from '../../types/dictionary';

export function ServicesPanel({ isAdmin }: { isAdmin: boolean }) {
  const { showError, showSuccess } = useToast();
  const [items, setItems] = useState<Service[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [editing, setEditing] = useState<Service | 'new' | null>(null);
  const [deleting, setDeleting] = useState<Service | null>(null);
  const [form, setForm] = useState({ name: '', unit: '' });
  const [isPending, setIsPending] = useState(false);

  const load = useCallback(async () => {
    setIsLoading(true);
    try {
      setItems(await getServices({ limit: 500 }));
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
      const payload = { name: form.name.trim(), unit: form.unit.trim() || null };
      if (editing === 'new') {
        await createService(payload);
        showSuccess('Услуга добавлена');
      } else if (editing?.id) {
        await updateService(editing.id, payload);
        showSuccess('Услуга обновлена');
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
    if (!deleting?.id) return;
    setIsPending(true);
    try {
      await deleteService(deleting.id);
      showSuccess('Услуга удалена');
      setDeleting(null);
      await load();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const columns: Array<TableColumn<Service>> = [
    ...(isAdmin ? [{ key: 'id', title: 'Код', render: (row: Service) => row.id ?? '—' }] : []),
    { key: 'name', title: 'Название услуги', render: (row) => row.name },
    { key: 'unit', title: 'Единица измерения', render: (row) => row.unit ?? '—' },
    ...(isAdmin
      ? [
          {
            key: 'actions',
            title: 'Действия',
            render: (row: Service) => (
              <div className="table-actions">
                <button
                  type="button"
                  className="btn btn--secondary btn--sm"
                  onClick={() => {
                    setForm({ name: row.name, unit: row.unit ?? '' });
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
    <div>
      <div className="section-toolbar">
        <h2 className="section-toolbar__title">Услуги</h2>
        {isAdmin && (
          <button
            type="button"
            className="btn btn--primary"
            onClick={() => {
              setForm({ name: '', unit: '' });
              setEditing('new');
            }}
          >
            Добавить услугу
          </button>
        )}
      </div>
      <DataTable columns={columns} rows={items} rowKey={(row, index) => row.id ?? index} isLoading={isLoading} />

      <Modal isOpen={editing !== null} title={editing === 'new' ? 'Новая услуга' : 'Редактирование услуги'} onClose={() => setEditing(null)}>
        <form onSubmit={(event) => void handleSubmit(event)}>
          <TextField id="service-name" label="Название услуги" required maxLength={255} value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <TextField id="service-unit" label="Единица измерения" maxLength={50} placeholder="Например, шт, час, кг" hint="В каких единицах тарифицируется услуга" value={form.unit} onChange={(e) => setForm({ ...form, unit: e.target.value })} />
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setEditing(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Сохранение...' : 'Сохранить'}</button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        isOpen={deleting !== null}
        title="Удаление услуги"
        message={`Удалить услугу «${deleting?.name}»? Если услуга уже оказана гостям, база данных заблокирует удаление.`}
        confirmLabel="Удалить"
        isPending={isPending}
        onConfirm={() => void handleDelete()}
        onClose={() => setDeleting(null)}
      />
    </div>
  );
}
