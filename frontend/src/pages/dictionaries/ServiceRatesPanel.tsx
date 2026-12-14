import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { createServiceRate, deleteServiceRate, getServiceRates, getServices, updateServiceRate } from '../../api/dictionaries';
import { ConfirmDialog } from '../../components/ui/ConfirmDialog';
import { DataTable } from '../../components/ui/DataTable';
import type { TableColumn } from '../../components/ui/DataTable';
import { SelectField, TextField } from '../../components/ui/FormControls';
import { Modal } from '../../components/ui/Modal';
import { useToast } from '../../context/toast-context';
import type { Service, ServiceRate } from '../../types/dictionary';
import { formatDate, formatMoney, shiftIsoDate, todayIso } from '../../utils/format';

export function ServiceRatesPanel({ isAdmin }: { isAdmin: boolean }) {
  const { showError, showSuccess } = useToast();
  const [rows, setRows] = useState<ServiceRate[]>([]);
  const [services, setServices] = useState<Service[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [editing, setEditing] = useState<ServiceRate | 'new' | null>(null);
  const [deleting, setDeleting] = useState<ServiceRate | null>(null);
  const [form, setForm] = useState({ service_id: '', start_date: todayIso(), end_date: shiftIsoDate(365), price: '' });
  const [isPending, setIsPending] = useState(false);

  const load = useCallback(async () => {
    setIsLoading(true);
    try {
      const [rates, serviceList] = await Promise.all([getServiceRates({ limit: 1000 }), getServices({ limit: 500 })]);
      setRows(rates);
      setServices(serviceList);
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
        service_id: Number(form.service_id),
        start_date: form.start_date,
        end_date: form.end_date,
        price: Number(form.price),
      };
      if (editing === 'new') {
        await createServiceRate(payload);
        showSuccess('Тариф на услугу добавлен');
      } else if (editing?.id) {
        await updateServiceRate(editing.id, payload);
        showSuccess('Тариф на услугу обновлён');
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
      await deleteServiceRate(deleting.id);
      showSuccess('Тариф на услугу удалён');
      setDeleting(null);
      await load();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const columns: Array<TableColumn<ServiceRate>> = [
    ...(isAdmin ? [{ key: 'id', title: 'Код', render: (row: ServiceRate) => row.id }] : []),
    {
      key: 'service',
      title: 'Услуга',
      render: (row) => row.service_name ?? services.find((s) => s.id === row.service_id)?.name ?? `Услуга № ${row.service_id}`,
    },
    { key: 'start', title: 'Начало действия', render: (row) => formatDate(row.start_date) },
    { key: 'end', title: 'Окончание действия', render: (row) => formatDate(row.end_date) },
    { key: 'price', title: 'Цена за единицу', render: (row) => formatMoney(row.price) },
    ...(isAdmin
      ? [
          {
            key: 'actions',
            title: 'Действия',
            render: (row: ServiceRate) => (
              <div className="table-actions">
                <button
                  type="button"
                  className="btn btn--secondary btn--sm"
                  onClick={() => {
                    setForm({
                      service_id: row.service_id?.toString() ?? '',
                      start_date: row.start_date,
                      end_date: row.end_date,
                      price: row.price,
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
    <div>
      <div className="section-toolbar">
        <h2 className="section-toolbar__title">Тарифы на услуги</h2>
        {isAdmin && (
          <button
            type="button"
            className="btn btn--primary"
            onClick={() => {
              setForm({ service_id: '', start_date: todayIso(), end_date: shiftIsoDate(365), price: '' });
              setEditing('new');
            }}
          >
            Добавить тариф
          </button>
        )}
      </div>
      <DataTable columns={columns} rows={rows} rowKey={(row, index) => row.id ?? index} isLoading={isLoading} />

      <Modal isOpen={editing !== null} title={editing === 'new' ? 'Новый тариф на услугу' : 'Редактирование тарифа'} onClose={() => setEditing(null)}>
        <form onSubmit={(event) => void handleSubmit(event)}>
          <SelectField
            id="service-rate-service"
            label="Услуга"
            required
            value={form.service_id}
            onChange={(e) => setForm({ ...form, service_id: e.target.value })}
            options={services.filter((s) => s.id !== undefined).map((s) => ({ value: s.id!, label: s.name }))}
          />
          <div className="form-grid">
            <TextField id="service-rate-start" label="Дата начала" type="date" required value={form.start_date} onChange={(e) => setForm({ ...form, start_date: e.target.value })} />
            <TextField id="service-rate-end" label="Дата окончания" type="date" required hint="Должна быть позже даты начала" value={form.end_date} onChange={(e) => setForm({ ...form, end_date: e.target.value })} />
          </div>
          <TextField id="service-rate-price" label="Цена за единицу услуги, ₽" type="number" min={0} step={0.01} required value={form.price} onChange={(e) => setForm({ ...form, price: e.target.value })} />
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setEditing(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Сохранение...' : 'Сохранить'}</button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        isOpen={deleting !== null}
        title="Удаление тарифа на услугу"
        message={`Удалить тариф № ${deleting?.id}?`}
        confirmLabel="Удалить"
        isPending={isPending}
        onConfirm={() => void handleDelete()}
        onClose={() => setDeleting(null)}
      />
    </div>
  );
}
