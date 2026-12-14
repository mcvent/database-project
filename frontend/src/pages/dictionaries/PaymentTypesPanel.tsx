import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { createPaymentType, deletePaymentType, getPaymentTypes, updatePaymentType } from '../../api/dictionaries';
import { ConfirmDialog } from '../../components/ui/ConfirmDialog';
import { DataTable } from '../../components/ui/DataTable';
import type { TableColumn } from '../../components/ui/DataTable';
import { TextField } from '../../components/ui/FormControls';
import { Modal } from '../../components/ui/Modal';
import { useToast } from '../../context/toast-context';
import type { PaymentType } from '../../types/dictionary';
import { formatNumber } from '../../utils/format';

export function PaymentTypesPanel({ isAdmin }: { isAdmin: boolean }) {
  const { showError, showSuccess } = useToast();
  const [items, setItems] = useState<PaymentType[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [editing, setEditing] = useState<PaymentType | 'new' | null>(null);
  const [deleting, setDeleting] = useState<PaymentType | null>(null);
  const [form, setForm] = useState({ name: '', commision: '' });
  const [isPending, setIsPending] = useState(false);

  const load = useCallback(async () => {
    setIsLoading(true);
    try {
      setItems(await getPaymentTypes({ limit: 500 }));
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
      const payload = { name: form.name.trim(), commision: form.commision ? Number(form.commision) : null };
      if (editing === 'new') {
        await createPaymentType(payload);
        showSuccess('Способ оплаты добавлен');
      } else if (editing?.id) {
        await updatePaymentType(editing.id, payload);
        showSuccess('Способ оплаты обновлён');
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
      await deletePaymentType(deleting.id);
      showSuccess('Способ оплаты удалён');
      setDeleting(null);
      await load();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const columns: Array<TableColumn<PaymentType>> = [
    ...(isAdmin ? [{ key: 'id', title: 'Код', render: (row: PaymentType) => row.id ?? '—' }] : []),
    { key: 'name', title: 'Название способа оплаты', render: (row) => row.name },
    ...(isAdmin
      ? [
          { key: 'commision', title: 'Комиссия, %', render: (row: PaymentType) => formatNumber(row.commision, ' %') },
          {
            key: 'actions',
            title: 'Действия',
            render: (row: PaymentType) => (
              <div className="table-actions">
                <button
                  type="button"
                  className="btn btn--secondary btn--sm"
                  onClick={() => {
                    setForm({ name: row.name, commision: row.commision ?? '' });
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
        <h2 className="section-toolbar__title">Способы оплаты</h2>
        {isAdmin && (
          <button
            type="button"
            className="btn btn--primary"
            onClick={() => {
              setForm({ name: '', commision: '' });
              setEditing('new');
            }}
          >
            Добавить способ оплаты
          </button>
        )}
      </div>
      <DataTable columns={columns} rows={items} rowKey={(row, index) => row.id ?? index} isLoading={isLoading} />

      <Modal isOpen={editing !== null} title={editing === 'new' ? 'Новый способ оплаты' : 'Редактирование способа оплаты'} onClose={() => setEditing(null)}>
        <form onSubmit={(event) => void handleSubmit(event)}>
          <TextField id="payment-name" label="Название способа оплаты" required maxLength={50} value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <TextField id="payment-commision" label="Комиссия, %" type="number" min={0} max={99.99} step={0.01} hint="От 0 до 99,99. Поле видно только администратору" value={form.commision} onChange={(e) => setForm({ ...form, commision: e.target.value })} />
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setEditing(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Сохранение...' : 'Сохранить'}</button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        isOpen={deleting !== null}
        title="Удаление способа оплаты"
        message={`Удалить способ оплаты «${deleting?.name}»?`}
        confirmLabel="Удалить"
        isPending={isPending}
        onConfirm={() => void handleDelete()}
        onClose={() => setDeleting(null)}
      />
    </div>
  );
}
