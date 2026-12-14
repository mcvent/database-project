import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import type { ReferenceData } from '../../api/reference';
import { createRoom, deleteRoom, getRoomTypeDetails, updateRoom } from '../../api/rooms';
import { ConfirmDialog } from '../../components/ui/ConfirmDialog';
import { DataTable } from '../../components/ui/DataTable';
import type { TableColumn } from '../../components/ui/DataTable';
import { TextField } from '../../components/ui/FormControls';
import { Modal } from '../../components/ui/Modal';
import { useToast } from '../../context/toast-context';
import type { Room, RoomTypeDetails } from '../../types/dictionary';
import { formatMoney, formatNumber } from '../../utils/format';

interface RoomTypesMasterDetailProps {
  reference: ReferenceData;
  isAdmin: boolean;
  onDataChanged: () => Promise<void>;
}

export function RoomTypesMasterDetail({ reference, isAdmin, onDataChanged }: RoomTypesMasterDetailProps) {
  const { showError, showSuccess } = useToast();
  const [selectedTypeId, setSelectedTypeId] = useState<number | null>(reference.roomTypes[0]?.id ?? null);
  const [details, setDetails] = useState<RoomTypeDetails | null>(null);
  const [isLoadingDetails, setIsLoadingDetails] = useState(false);
  const [editingRoom, setEditingRoom] = useState<Room | 'new' | null>(null);
  const [deletingRoom, setDeletingRoom] = useState<Room | null>(null);
  const [form, setForm] = useState({ room_number: '', floor: '', capacity: '2', area: '' });
  const [isPending, setIsPending] = useState(false);

  const loadDetails = useCallback(async (id: number) => {
    setIsLoadingDetails(true);
    try {
      setDetails(await getRoomTypeDetails(id));
    } catch (error) {
      showError(error);
      setDetails(null);
    } finally {
      setIsLoadingDetails(false);
    }
  }, [showError]);

  useEffect(() => {
    if (selectedTypeId !== null) {
      void loadDetails(selectedTypeId);
    }
  }, [selectedTypeId, loadDetails]);

  const handleSubmitRoom = async (event: FormEvent) => {
    event.preventDefault();
    if (!selectedTypeId) return;
    setIsPending(true);
    try {
      const payload = {
        room_type_id: selectedTypeId,
        room_number: form.room_number.trim(),
        floor: form.floor ? Number(form.floor) : null,
        capacity: form.capacity ? Number(form.capacity) : null,
        area: form.area ? Number(form.area) : null,
      };
      if (editingRoom === 'new') {
        await createRoom(payload);
        showSuccess('Номер добавлен');
      } else if (editingRoom) {
        await updateRoom(editingRoom.id, payload);
        showSuccess('Номер обновлён');
      }
      setEditingRoom(null);
      await Promise.all([loadDetails(selectedTypeId), onDataChanged()]);
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const handleDeleteRoom = async () => {
    if (!deletingRoom || !selectedTypeId) return;
    setIsPending(true);
    try {
      await deleteRoom(deletingRoom.id);
      showSuccess('Номер удалён');
      setDeletingRoom(null);
      await Promise.all([loadDetails(selectedTypeId), onDataChanged()]);
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const roomColumns: Array<TableColumn<Room>> = [
    { key: 'number', title: 'Номер комнаты', render: (row) => row.room_number },
    { key: 'floor', title: 'Этаж', render: (row) => row.floor ?? '—' },
    { key: 'capacity', title: 'Вместимость, гостей', render: (row) => row.capacity ?? '—' },
    { key: 'area', title: 'Площадь, м²', render: (row) => formatNumber(row.area) },
    ...(isAdmin
      ? [
          {
            key: 'actions',
            title: 'Действия',
            render: (row: Room) => (
              <div className="table-actions">
                <button
                  type="button"
                  className="btn btn--secondary btn--sm"
                  onClick={() => {
                    setForm({
                      room_number: row.room_number,
                      floor: row.floor?.toString() ?? '',
                      capacity: row.capacity?.toString() ?? '',
                      area: row.area ?? '',
                    });
                    setEditingRoom(row);
                  }}
                >
                  Редактировать
                </button>
                <button type="button" className="btn btn--danger-soft btn--sm" onClick={() => setDeletingRoom(row)}>
                  Удалить
                </button>
              </div>
            ),
          },
        ]
      : []),
  ];

  return (
    <div className="master-grid">
      <div>
        <h2 className="section-toolbar__title" style={{ marginBottom: '0.75rem' }}>Типы номеров</h2>
        <div className="master-list">
          {reference.roomTypes.map((type) => (
            <button
              key={type.id}
              type="button"
              className={`master-item${selectedTypeId === type.id ? ' master-item--active' : ''}`}
              onClick={() => setSelectedTypeId(type.id)}
            >
              <span className="master-item__title">{type.name}</span>
              <span className="master-item__meta">
                {type.hotel_id ? reference.hotelName(type.hotel_id) : 'Гостиница не указана'}
              </span>
            </button>
          ))}
        </div>
      </div>

      <div>
        {isLoadingDetails ? (
          <div className="table-state"><div className="spinner" aria-hidden="true" /><span>Загрузка карточки типа...</span></div>
        ) : details ? (
          <>
            <div className="section-toolbar">
              <div>
                <h2 className="section-toolbar__title">{details.name}</h2>
                <p className="form-hint">{reference.hotelName(details.hotel_id)} · {details.description ?? 'Без описания'}</p>
              </div>
              {isAdmin && (
                <button
                  type="button"
                  className="btn btn--primary"
                  onClick={() => {
                    setForm({ room_number: '', floor: '1', capacity: '2', area: '' });
                    setEditingRoom('new');
                  }}
                >
                  Добавить номер
                </button>
              )}
            </div>

            <h3 style={{ marginTop: '1.25rem', marginBottom: '0.625rem', fontSize: '1rem' }}>Номера данного типа</h3>
            <DataTable columns={roomColumns} rows={details.rooms} rowKey={(row) => row.id} emptyText="Для этого типа ещё не заведено ни одного номера" />

            <h3 style={{ marginTop: '1.5rem', marginBottom: '0.625rem', fontSize: '1rem' }}>Тарифы на проживание</h3>
            <DataTable
              columns={[
                { key: 'start', title: 'Начало действия', render: (row) => row.start_date.split('-').reverse().join('.') },
                { key: 'end', title: 'Окончание действия', render: (row) => row.end_date.split('-').reverse().join('.') },
                { key: 'price', title: 'Цена за ночь', render: (row) => formatMoney(row.price_per_night) },
              ]}
              rows={details.room_rates}
              rowKey={(row) => row.id}
              emptyText="Для этого типа номера тарифы не заданы"
            />
          </>
        ) : (
          <div className="table-state">Выберите тип номера в списке слева</div>
        )}
      </div>

      <Modal isOpen={editingRoom !== null} title={editingRoom === 'new' ? 'Новый номер' : 'Редактирование номера'} onClose={() => setEditingRoom(null)}>
        <form onSubmit={(event) => void handleSubmitRoom(event)}>
          <TextField id="room-number" label="Номер комнаты" required maxLength={20} placeholder="Например, 105" value={form.room_number} onChange={(e) => setForm({ ...form, room_number: e.target.value })} />
          <div className="form-grid">
            <TextField id="room-floor" label="Этаж" type="number" value={form.floor} onChange={(e) => setForm({ ...form, floor: e.target.value })} />
            <TextField id="room-capacity" label="Вместимость, гостей" type="number" min={1} hint="Триггер базы данных не допустит заселения больше гостей" value={form.capacity} onChange={(e) => setForm({ ...form, capacity: e.target.value })} />
          </div>
          <TextField id="room-area" label="Площадь, м²" type="number" min={0} step={0.1} value={form.area} onChange={(e) => setForm({ ...form, area: e.target.value })} />
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setEditingRoom(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Сохранение...' : 'Сохранить'}</button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        isOpen={deletingRoom !== null}
        title="Удаление номера"
        message={`Удалить комнату № ${deletingRoom?.room_number}? Номер с историей проживаний удалить нельзя.`}
        confirmLabel="Удалить"
        isPending={isPending}
        onConfirm={() => void handleDeleteRoom()}
        onClose={() => setDeletingRoom(null)}
      />
    </div>
  );
}
