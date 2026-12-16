import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { cancelBookingViaView, createBookingViaView, createTwoGuestsViaView, getBookings, updateBookingViaView } from '../api/bookings';
import { ConfirmDialog } from '../components/ui/ConfirmDialog';
import { DataTable } from '../components/ui/DataTable';
import type { TableColumn } from '../components/ui/DataTable';
import { SelectField, TextField } from '../components/ui/FormControls';
import { Modal } from '../components/ui/Modal';
import { useToast } from '../context/toast-context';
import { useReferenceData } from '../hooks/useReferenceData';
import type { Booking } from '../types/booking';
import { formatDate, formatMoney, shiftIsoDate, todayIso } from '../utils/format';
import '../styles/forms.css';

type BookingModal = 'passport' | 'two-guests' | 'edit' | null;

export function BookingsPage() {
  const { showError, showSuccess } = useToast();
  const { reference, isLoading: isRefLoading, reload } = useReferenceData();
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [statusFilter, setStatusFilter] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [activeModal, setActiveModal] = useState<BookingModal>(null);
  const [editingBooking, setEditingBooking] = useState<Booking | null>(null);
  const [cancellingBooking, setCancellingBooking] = useState<Booking | null>(null);
  const [isPending, setIsPending] = useState(false);

  const [passportForm, setPassportForm] = useState({
    client_passport: '',
    room_type_id: '',
    status_id: '1',
    check_in_date: todayIso(),
    check_out_date: shiftIsoDate(3),
    guests_count: '2',
    prepayment: '0',
  });
  const [twoGuestsForm, setTwoGuestsForm] = useState({
    client_id: '',
    room_type_id: '',
    check_in_date: todayIso(),
    check_out_date: shiftIsoDate(3),
    prepayment: '0',
  });
  const [editForm, setEditForm] = useState({ status_id: '', guests_count: '1' });

  const loadBookings = useCallback(async () => {
    setIsLoading(true);
    try {
      setBookings(await getBookings({ status_id: statusFilter ? Number(statusFilter) : undefined, limit: 500 }));
    } catch (error) {
      showError(error);
    } finally {
      setIsLoading(false);
    }
  }, [showError, statusFilter]);

  useEffect(() => {
    void loadBookings();
  }, [loadBookings]);

  const refreshAll = async () => {
    await Promise.all([loadBookings(), reload()]);
  };

  const handlePassportSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setIsPending(true);
    try {
      const created = await createBookingViaView({
        client_passport: passportForm.client_passport.trim(),
        room_type_id: Number(passportForm.room_type_id),
        status_id: Number(passportForm.status_id),
        check_in_date: passportForm.check_in_date,
        check_out_date: passportForm.check_out_date,
        guests_count: Number(passportForm.guests_count),
        prepayment: Number(passportForm.prepayment || 0),
      });
      showSuccess('Бронь оформлена через представление', `Создана бронь № ${created.id}. Предоплата при сумме больше нуля зарегистрирована автоматически.`);
      setActiveModal(null);
      await refreshAll();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const handleTwoGuestsSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setIsPending(true);
    try {
      const created = await createTwoGuestsViaView({
        client_id: Number(twoGuestsForm.client_id),
        room_type_id: Number(twoGuestsForm.room_type_id),
        status_id: 1,
        check_in_date: twoGuestsForm.check_in_date,
        check_out_date: twoGuestsForm.check_out_date,
        guests_count: 2,
        prepayment: Number(twoGuestsForm.prepayment || 0),
      });
      showSuccess('Быстрая бронь на 2 гостей создана', `Номер брони: ${created.id}`);
      setActiveModal(null);
      await refreshAll();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const handleEditSubmit = async (event: FormEvent) => {
    event.preventDefault();
    if (!editingBooking) return;
    setIsPending(true);
    try {
      await updateBookingViaView(editingBooking.id, {
        status_id: Number(editForm.status_id),
        guests_count: Number(editForm.guests_count),
      });
      showSuccess('Бронь обновлена через представление');
      setActiveModal(null);
      setEditingBooking(null);
      await refreshAll();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const handleCancel = async () => {
    if (!cancellingBooking) return;
    setIsPending(true);
    try {
      await cancelBookingViaView(cancellingBooking.id);
      showSuccess('Бронь отменена', 'Триггер базы данных перевёл бронь в статус «Отменена заказчиком» и создал возврат предоплаты.');
      setCancellingBooking(null);
      await refreshAll();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const columns: Array<TableColumn<Booking>> = [
    { key: 'id', title: 'Код брони', render: (row) => row.id },
    { key: 'client', title: 'Клиент', render: (row) => reference?.clientName(row.client_id) ?? row.client_id },
    { key: 'room-type', title: 'Тип номера', render: (row) => reference?.roomTypeName(row.room_type_id) ?? row.room_type_id },
    { key: 'dates', title: 'Заезд — выезд', render: (row) => `${formatDate(row.check_in_date)} — ${formatDate(row.check_out_date)}` },
    { key: 'guests', title: 'Гостей', render: (row) => row.guests_count ?? '—' },
    { key: 'status', title: 'Статус', render: (row) => reference?.statusName(row.status_id) ?? row.status_id },
    { key: 'prepayment', title: 'Предоплата', render: (row) => formatMoney(row.prepayment) },
    {
      key: 'actions',
      title: 'Действия',
      render: (row) =>
        reference?.statusName(row.status_id) === 'Ожидание приезда' ? (
          <div className="table-actions">
            <button
              type="button"
              className="btn btn--secondary btn--sm"
              onClick={() => {
                setEditingBooking(row);
                setEditForm({ status_id: row.status_id.toString(), guests_count: row.guests_count?.toString() ?? '1' });
                setActiveModal('edit');
              }}
            >
              Изменить
            </button>
            <button type="button" className="btn btn--danger-soft btn--sm" onClick={() => setCancellingBooking(row)}>
              Отменить бронь
            </button>
          </div>
        ) : (
          <span className="form-hint">—</span>
        ),
    },
  ];

  return (
    <>
      <div className="page-header">
        <h1>Бронирования</h1>
        <p>Создание, изменение и отмена бронирований через обновляемые представления базы данных с автоматическим учётом предоплат.</p>
      </div>

      <div className="page-card" style={{ marginBottom: '1.25rem' }}>
        <div className="section-toolbar">
          <div className="section-toolbar__actions">
            <button
              type="button"
              className="btn btn--primary"
              onClick={() => {
                setPassportForm({ client_passport: '', room_type_id: '', status_id: reference?.statuses[0]?.id.toString() ?? '1', check_in_date: todayIso(), check_out_date: shiftIsoDate(3), guests_count: '2', prepayment: '0' });
                setActiveModal('passport');
              }}
            >
              Оформить бронь по паспорту
            </button>
            <button
              type="button"
              className="btn btn--secondary"
              onClick={() => {
                setTwoGuestsForm({
                  client_id: '',
                  room_type_id: '',
                  check_in_date: todayIso(),
                  check_out_date: shiftIsoDate(3),
                  prepayment: '0',
                });
                setActiveModal('two-guests');
              }}
            >
              Быстрая бронь на 2 гостей
            </button>
          </div>
          <div style={{ minWidth: 240 }}>
            <SelectField
              id="booking-status-filter"
              label="Фильтр по статусу"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              options={(reference?.statuses ?? []).map((s) => ({ value: s.id, label: s.name }))}
              placeholder="Все статусы"
            />
          </div>
        </div>
        <DataTable columns={columns} rows={bookings} rowKey={(row) => row.id} isLoading={isLoading || isRefLoading} />
      </div>

      <Modal isOpen={activeModal === 'passport'} title="Оформление брони по паспорту клиента" onClose={() => setActiveModal(null)}>
        <form onSubmit={(event) => void handlePassportSubmit(event)}>
          <TextField
            id="booking-passport"
            label="Серия и номер паспорта клиента"
            required
            minLength={3}
            maxLength={50}
            placeholder="Например, 4510 123456"
            hint="Триггер представления сам найдёт клиента по паспорту. Для проверки: 4510 123456"
            value={passportForm.client_passport}
            onChange={(e) => setPassportForm({ ...passportForm, client_passport: e.target.value })}
          />
          <SelectField
            id="booking-room-type"
            label="Тип номера"
            required
            value={passportForm.room_type_id}
            onChange={(e) => setPassportForm({ ...passportForm, room_type_id: e.target.value })}
            options={(reference?.roomTypes ?? []).map((t) => ({ value: t.id, label: t.hotel_id ? `${t.name} — ${reference?.hotelName(t.hotel_id)}` : t.name }))}
          />
          <SelectField
            id="booking-status"
            label="Статус бронирования"
            required
            value={passportForm.status_id}
            onChange={(e) => setPassportForm({ ...passportForm, status_id: e.target.value })}
            options={(reference?.statuses ?? []).map((s) => ({ value: s.id, label: s.name }))}
          />
          <div className="form-grid">
            <TextField id="booking-check-in" label="Плановая дата заезда" type="date" required value={passportForm.check_in_date} onChange={(e) => setPassportForm({ ...passportForm, check_in_date: e.target.value })} />
            <TextField id="booking-check-out" label="Плановая дата выезда" type="date" required value={passportForm.check_out_date} onChange={(e) => setPassportForm({ ...passportForm, check_out_date: e.target.value })} />
            <TextField id="booking-guests" label="Количество гостей" type="number" min={1} required value={passportForm.guests_count} onChange={(e) => setPassportForm({ ...passportForm, guests_count: e.target.value })} />
            <TextField id="booking-prepayment" label="Сумма предоплаты, ₽" type="number" min={0} step={0.01} hint="При сумме больше нуля платёж создаётся автоматически" value={passportForm.prepayment} onChange={(e) => setPassportForm({ ...passportForm, prepayment: e.target.value })} />
          </div>
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setActiveModal(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Оформление...' : 'Оформить бронь'}</button>
          </div>
        </form>
      </Modal>

      <Modal isOpen={activeModal === 'two-guests'} title="Быстрая бронь на двух гостей" onClose={() => setActiveModal(null)}>
        <form onSubmit={(event) => void handleTwoGuestsSubmit(event)}>
          <p className="form-hint" style={{ marginBottom: '1rem' }}>
            Шаблон для стандартной брони на двух гостей со статусом «Ожидание приезда». Представление с каскадной проверкой условий и триггер базы данных проконтролируют статус, число гостей и корректность дат.
          </p>
          <SelectField
            id="two-guests-client"
            label="Клиент"
            required
            value={twoGuestsForm.client_id}
            onChange={(e) => setTwoGuestsForm({ ...twoGuestsForm, client_id: e.target.value })}
            options={(reference?.clients ?? []).map((c) => ({ value: c.id, label: c.full_name }))}
          />
          <SelectField
            id="two-guests-room-type"
            label="Тип номера"
            required
            value={twoGuestsForm.room_type_id}
            onChange={(e) => setTwoGuestsForm({ ...twoGuestsForm, room_type_id: e.target.value })}
            options={(reference?.roomTypes ?? []).map((t) => ({ value: t.id, label: t.name }))}
          />
          <div className="form-grid">
            <TextField id="two-guests-check-in" label="Плановая дата заезда" type="date" required value={twoGuestsForm.check_in_date} onChange={(e) => setTwoGuestsForm({ ...twoGuestsForm, check_in_date: e.target.value })} />
            <TextField id="two-guests-check-out" label="Плановая дата выезда" type="date" required value={twoGuestsForm.check_out_date} onChange={(e) => setTwoGuestsForm({ ...twoGuestsForm, check_out_date: e.target.value })} />
          </div>
          <TextField id="two-guests-prepayment" label="Сумма предоплаты, ₽" type="number" min={0} step={0.01} value={twoGuestsForm.prepayment} onChange={(e) => setTwoGuestsForm({ ...twoGuestsForm, prepayment: e.target.value })} />
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setActiveModal(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Создание...' : 'Создать бронь на 2 гостей'}</button>
          </div>
        </form>
      </Modal>

      <Modal isOpen={activeModal === 'edit'} title={`Изменение активной брони № ${editingBooking?.id}`} onClose={() => setActiveModal(null)}>
        <form onSubmit={(event) => void handleEditSubmit(event)}>
          <p className="form-hint" style={{ marginBottom: '1rem' }}>
            Изменение выполняется через представление активных броней. Сменить клиента нельзя, а выбор статуса «Отменена заказчиком» автоматически создаст возврат предоплаты.
          </p>
          <SelectField
            id="edit-booking-status"
            label="Новый статус бронирования"
            required
            value={editForm.status_id}
            onChange={(e) => setEditForm({ ...editForm, status_id: e.target.value })}
            options={(reference?.statuses ?? []).map((s) => ({ value: s.id, label: s.name }))}
          />
          <TextField id="edit-booking-guests" label="Новое количество гостей" type="number" min={1} required value={editForm.guests_count} onChange={(e) => setEditForm({ ...editForm, guests_count: e.target.value })} />
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setActiveModal(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Сохранение...' : 'Сохранить изменения'}</button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        isOpen={cancellingBooking !== null}
        title="Отмена бронирования"
        message={`Отменить бронь № ${cancellingBooking?.id} на имя ${cancellingBooking ? reference?.clientName(cancellingBooking.client_id) : ''}? Предоплата будет возвращена автоматически.`}
        confirmLabel="Отменить бронь"
        isPending={isPending}
        onConfirm={() => void handleCancel()}
        onClose={() => setCancellingBooking(null)}
      />
    </>
  );
}
