import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { createRoomRate, deleteRoomRate, getRoomTypes, updateRoomRate } from '../../api/dictionaries';
import { getRoomTypeDetails } from '../../api/rooms';
import { ConfirmDialog } from '../../components/ui/ConfirmDialog';
import { DataTable } from '../../components/ui/DataTable';
import type { TableColumn } from '../../components/ui/DataTable';
import { SelectField, TextField } from '../../components/ui/FormControls';
import { Modal } from '../../components/ui/Modal';
import { useToast } from '../../context/toast-context';
import type { RoomRate, RoomType } from '../../types/dictionary';
import { formatDate, formatMoney, shiftIsoDate, todayIso } from '../../utils/format';

interface RateRow extends RoomRate {
  room_type_name: string;
}

export function RoomRatesPanel({ isAdmin }: { isAdmin: boolean }) {
  const { showError, showSuccess } = useToast();
  const [rows, setRows] = useState<RateRow[]>([]);
  const [roomTypes, setRoomTypes] = useState<RoomType[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [editing, setEditing] = useState<RateRow | 'new' | null>(null);
  const [deleting, setDeleting] = useState<RateRow | null>(null);
  const [form, setForm] = useState({ room_type_id: '', start_date: todayIso(), end_date: shiftIsoDate(365), price_per_night: '' });
  const [isPending, setIsPending] = useState(false);

  const load = useCallback(async () => {
    setIsLoading(true);
    try {
      const types = await getRoomTypes({ limit: 500 });
      setRoomTypes(types);
      const withIds = types.filter((type): type is RoomType & { id: number } => type.id !== undefined);
      const details = await Promise.all(withIds.map((type) => getRoomTypeDetails(type.id)));
      const collected: RateRow[] = details.flatMap((detail) =>
        detail.room_rates.map((rate) => ({ ...rate, room_type_name: detail.name })),
      );
      setRows(collected.sort((a, b) => a.id - b.id));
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
        room_type_id: Number(form.room_type_id),
        start_date: form.start_date,
        end_date: form.end_date,
        price_per_night: Number(form.price_per_night),
      };
      if (editing === 'new') {
        await createRoomRate(payload);
        showSuccess('Тариф на проживание добавлен');
      } else if (editing) {
        await updateRoomRate(editing.id, payload);
        showSuccess('Тариф на проживание обновлён');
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
      await deleteRoomRate(deleting.id);
      showSuccess('Тариф удалён');
      setDeleting(null);
      await load();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const columns: Array<TableColumn<RateRow>> = [
    ...(isAdmin ? [{ key: 'id', title: 'Код', render: (row: RateRow) => row.id }] : []),
    { key: 'type', title: 'Тип номера', render: (row) => row.room_type_name },
    { key: 'start', title: 'Начало действия', render: (row) => formatDate(row.start_date) },
    { key: 'end', title: 'Окончание действия', render: (row) => formatDate(row.end_date) },
    { key: 'price', title: 'Цена за ночь', render: (row) => formatMoney(row.price_per_night) },
    ...(isAdmin
      ? [
          {
            key: 'actions',
            title: 'Действия',
            render: (row: RateRow) => (
              <div className="table-actions">
                <button
                  type="button"
                  className="btn btn--secondary btn--sm"
                  onClick={() => {
                    setForm({
                      room_type_id: row.room_type_id.toString(),
                      start_date: row.start_date,
                      end_date: row.end_date,
                      price_per_night: row.price_per_night,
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
        <h2 className="section-toolbar__title">Тарифы на проживание</h2>
        {isAdmin && (
          <button
            type="button"
            className="btn btn--primary"
            onClick={() => {
              setForm({ room_type_id: '', start_date: todayIso(), end_date: shiftIsoDate(365), price_per_night: '' });
              setEditing('new');
            }}
          >
            Добавить тариф
          </button>
        )}
      </div>
      <DataTable columns={columns} rows={rows} rowKey={(row) => row.id} isLoading={isLoading} />

      <Modal isOpen={editing !== null} title={editing === 'new' ? 'Новый тариф на проживание' : 'Редактирование тарифа'} onClose={() => setEditing(null)}>
        <form onSubmit={(event) => void handleSubmit(event)}>
          <SelectField
            id="rate-room-type"
            label="Тип номера"
            required
            value={form.room_type_id}
            onChange={(e) => setForm({ ...form, room_type_id: e.target.value })}
            options={roomTypes.filter((t) => t.id !== undefined).map((t) => ({ value: t.id!, label: t.name }))}
          />
          <div className="form-grid">
            <TextField id="rate-start" label="Дата начала" type="date" required value={form.start_date} onChange={(e) => setForm({ ...form, start_date: e.target.value })} />
            <TextField id="rate-end" label="Дата окончания" type="date" required hint="Должна быть позже даты начала" value={form.end_date} onChange={(e) => setForm({ ...form, end_date: e.target.value })} />
          </div>
          <TextField id="rate-price" label="Цена за одну ночь, ₽" type="number" min={0.01} step={0.01} required value={form.price_per_night} onChange={(e) => setForm({ ...form, price_per_night: e.target.value })} />
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setEditing(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Сохранение...' : 'Сохранить'}</button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        isOpen={deleting !== null}
        title="Удаление тарифа"
        message={`Удалить тариф № ${deleting?.id} для типа «${deleting?.room_type_name}»?`}
        confirmLabel="Удалить"
        isPending={isPending}
        onConfirm={() => void handleDelete()}
        onClose={() => setDeleting(null)}
      />
    </div>
  );
}
