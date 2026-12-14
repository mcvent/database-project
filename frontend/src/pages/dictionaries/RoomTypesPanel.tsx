import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { createRoomType, deleteRoomType, getHotels, getRoomTypes, updateRoomType } from '../../api/dictionaries';
import { ConfirmDialog } from '../../components/ui/ConfirmDialog';
import { DataTable } from '../../components/ui/DataTable';
import type { TableColumn } from '../../components/ui/DataTable';
import { SelectField, TextAreaField, TextField } from '../../components/ui/FormControls';
import { Modal } from '../../components/ui/Modal';
import { useAuth } from '../../context/auth-context';
import { useToast } from '../../context/toast-context';
import type { Hotel, RoomType } from '../../types/dictionary';
import { loadReferenceData } from '../../api/reference';

export function RoomTypesPanel({ isAdmin }: { isAdmin: boolean }) {
  const { user } = useAuth();
  const { showError, showSuccess } = useToast();
  const [items, setItems] = useState<RoomType[]>([]);
  const [hotels, setHotels] = useState<Hotel[]>([]);
  const [hotelNames, setHotelNames] = useState<Record<number, string>>({});
  const [isLoading, setIsLoading] = useState(true);
  const [editing, setEditing] = useState<RoomType | 'new' | null>(null);
  const [deleting, setDeleting] = useState<RoomType | null>(null);
  const [form, setForm] = useState({ hotel_id: '', name: '', description: '' });
  const [isPending, setIsPending] = useState(false);

  const load = useCallback(async () => {
    if (!user) return;
    setIsLoading(true);
    try {
      const [roomTypes, reference] = await Promise.all([
        getRoomTypes({ limit: 500 }),
        loadReferenceData(user.role),
      ]);
      setItems(roomTypes);
      const names: Record<number, string> = {};
      for (const hotel of reference.hotels) names[hotel.id] = hotel.name;
      setHotelNames(names);
      if (isAdmin) {
        setHotels(await getHotels({ limit: 500 }));
      }
    } catch (error) {
      showError(error);
    } finally {
      setIsLoading(false);
    }
  }, [isAdmin, showError, user]);

  useEffect(() => {
    void load();
  }, [load]);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setIsPending(true);
    try {
      const payload = {
        hotel_id: Number(form.hotel_id),
        name: form.name.trim(),
        description: form.description.trim() || null,
      };
      if (editing === 'new') {
        await createRoomType(payload);
        showSuccess('Тип номера добавлен');
      } else if (editing?.id) {
        await updateRoomType(editing.id, payload);
        showSuccess('Тип номера обновлён');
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
      await deleteRoomType(deleting.id);
      showSuccess('Тип номера удалён');
      setDeleting(null);
      await load();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const columns: Array<TableColumn<RoomType>> = [
    ...(isAdmin ? [{ key: 'id', title: 'Код', render: (row: RoomType) => row.id ?? '—' }] : []),
    { key: 'name', title: 'Название типа номера', render: (row) => row.name },
    { key: 'description', title: 'Описание', render: (row) => row.description ?? '—' },
    ...(isAdmin
      ? [
          { key: 'hotel', title: 'Гостиница', render: (row: RoomType) => (row.hotel_id ? hotelNames[row.hotel_id] ?? `Код ${row.hotel_id}` : '—') },
          {
            key: 'actions',
            title: 'Действия',
            render: (row: RoomType) => (
              <div className="table-actions">
                <button
                  type="button"
                  className="btn btn--secondary btn--sm"
                  onClick={() => {
                    setForm({ hotel_id: row.hotel_id?.toString() ?? '', name: row.name, description: row.description ?? '' });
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
        <h2 className="section-toolbar__title">Типы номеров</h2>
        {isAdmin && (
          <button
            type="button"
            className="btn btn--primary"
            onClick={() => {
              setForm({ hotel_id: '', name: '', description: '' });
              setEditing('new');
            }}
          >
            Добавить тип номера
          </button>
        )}
      </div>
      <DataTable columns={columns} rows={items} rowKey={(row, index) => row.id ?? index} isLoading={isLoading} />

      <Modal isOpen={editing !== null} title={editing === 'new' ? 'Новый тип номера' : 'Редактирование типа номера'} onClose={() => setEditing(null)}>
        <form onSubmit={(event) => void handleSubmit(event)}>
          <SelectField
            id="room-type-hotel"
            label="Гостиница"
            required
            value={form.hotel_id}
            onChange={(e) => setForm({ ...form, hotel_id: e.target.value })}
            options={hotels.filter((h) => h.id !== undefined).map((h) => ({ value: h.id!, label: h.name }))}
          />
          <TextField id="room-type-name" label="Название типа номера" required maxLength={100} placeholder="Например, Люкс или Стандарт" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <TextAreaField id="room-type-description" label="Описание" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setEditing(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Сохранение...' : 'Сохранить'}</button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        isOpen={deleting !== null}
        title="Удаление типа номера"
        message={`Удалить тип номера «${deleting?.name}»? Удаление возможно, только если по типу нет номеров и бронирований.`}
        confirmLabel="Удалить"
        isPending={isPending}
        onConfirm={() => void handleDelete()}
        onClose={() => setDeleting(null)}
      />
    </div>
  );
}
