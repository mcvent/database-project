import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { createHotel, deleteHotel, getHotels, updateHotel } from '../../api/dictionaries';
import { ConfirmDialog } from '../../components/ui/ConfirmDialog';
import { DataTable } from '../../components/ui/DataTable';
import type { TableColumn } from '../../components/ui/DataTable';
import { TextField } from '../../components/ui/FormControls';
import { Modal } from '../../components/ui/Modal';
import { useToast } from '../../context/toast-context';
import type { Hotel } from '../../types/dictionary';
import { formatNumber } from '../../utils/format';

interface HotelsPanelProps {
  isAdmin: boolean;
}

export function HotelsPanel({ isAdmin }: HotelsPanelProps) {
  const { showError, showSuccess } = useToast();
  const [hotels, setHotels] = useState<Hotel[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [editing, setEditing] = useState<Hotel | 'new' | null>(null);
  const [deleting, setDeleting] = useState<Hotel | null>(null);
  const [isPending, setIsPending] = useState(false);
  const [form, setForm] = useState({ name: '', address: '', rating: '', stars: '' });

  const load = useCallback(async () => {
    setIsLoading(true);
    try {
      setHotels(await getHotels({ limit: 500 }));
    } catch (error) {
      showError(error);
    } finally {
      setIsLoading(false);
    }
  }, [showError]);

  useEffect(() => {
    void load();
  }, [load]);

  const openCreate = () => {
    setForm({ name: '', address: '', rating: '', stars: '' });
    setEditing('new');
  };

  const openEdit = (hotel: Hotel) => {
    setForm({
      name: hotel.name,
      address: hotel.address ?? '',
      rating: hotel.rating ?? '',
      stars: hotel.stars?.toString() ?? '',
    });
    setEditing(hotel);
  };

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setIsPending(true);
    try {
      const payload = {
        name: form.name.trim(),
        address: form.address.trim() || null,
        rating: form.rating ? Number(form.rating) : null,
        stars: form.stars ? Number(form.stars) : null,
      };
      if (editing === 'new') {
        await createHotel(payload);
        showSuccess('Гостиница добавлена');
      } else if (editing?.id) {
        await updateHotel(editing.id, payload);
        showSuccess('Гостиница обновлена');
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
      await deleteHotel(deleting.id);
      showSuccess('Гостиница удалена');
      setDeleting(null);
      await load();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const columns: Array<TableColumn<Hotel>> = [
    ...(isAdmin ? [{ key: 'id', title: 'Код', render: (row: Hotel) => row.id ?? '—' }] : []),
    { key: 'name', title: 'Название гостиницы', render: (row) => row.name },
    { key: 'address', title: 'Адрес', render: (row) => row.address ?? '—' },
    { key: 'stars', title: 'Звёздность', render: (row) => (row.stars ? `${row.stars} ★` : '—') },
    ...(isAdmin
      ? [
          { key: 'rating', title: 'Рейтинг', render: (row: Hotel) => formatNumber(row.rating) },
          {
            key: 'actions',
            title: 'Действия',
            render: (row: Hotel) => (
              <div className="table-actions">
                <button type="button" className="btn btn--secondary btn--sm" onClick={() => openEdit(row)}>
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
        <h2 className="section-toolbar__title">Гостиницы</h2>
        {isAdmin && (
          <button type="button" className="btn btn--primary" onClick={openCreate}>
            Добавить гостиницу
          </button>
        )}
      </div>
      <DataTable columns={columns} rows={hotels} rowKey={(row, index) => row.id ?? index} isLoading={isLoading} />

      <Modal isOpen={editing !== null} title={editing === 'new' ? 'Новая гостиница' : 'Редактирование гостиницы'} onClose={() => setEditing(null)}>
        <form onSubmit={(event) => void handleSubmit(event)}>
          <TextField id="hotel-name" label="Название гостиницы" required maxLength={100} value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <TextField id="hotel-address" label="Адрес" maxLength={200} placeholder="Город, улица, дом" value={form.address} onChange={(e) => setForm({ ...form, address: e.target.value })} />
          <div className="form-grid">
            <TextField id="hotel-rating" label="Рейтинг" type="number" min={0} max={9.9} step={0.1} hint="От 0 до 9,9" value={form.rating} onChange={(e) => setForm({ ...form, rating: e.target.value })} />
            <TextField id="hotel-stars" label="Количество звёзд" type="number" min={1} max={5} hint="От 1 до 5" value={form.stars} onChange={(e) => setForm({ ...form, stars: e.target.value })} />
          </div>
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setEditing(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Сохранение...' : 'Сохранить'}</button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        isOpen={deleting !== null}
        title="Удаление гостиницы"
        message={`Удалить гостиницу «${deleting?.name}»? Если с ней связаны сотрудники или номера, база данных отклонит операцию.`}
        confirmLabel="Удалить"
        isPending={isPending}
        onConfirm={() => void handleDelete()}
        onClose={() => setDeleting(null)}
      />
    </div>
  );
}
