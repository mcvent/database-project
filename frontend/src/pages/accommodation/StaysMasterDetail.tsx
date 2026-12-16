import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import type { ReferenceData } from '../../api/reference';
import { getStayCost } from '../../api/reports';
import { createPayment, createProvidedService, createStay, deleteProvidedService, getStayDetails, updateStay } from '../../api/stays';
import { ConfirmDialog } from '../../components/ui/ConfirmDialog';
import { DataTable } from '../../components/ui/DataTable';
import type { TableColumn } from '../../components/ui/DataTable';
import { SelectField, TextField } from '../../components/ui/FormControls';
import { Modal } from '../../components/ui/Modal';
import { useToast } from '../../context/toast-context';
import type { Payment, ProvidedService, StayDetails } from '../../types/stay';
import { formatDate, formatMoney, todayIso } from '../../utils/format';

type ActiveModal = 'check-in' | 'checkout' | 'service' | 'payment' | null;

interface StaysMasterDetailProps {
  reference: ReferenceData;
  onDataChanged: () => Promise<void>;
}

export function StaysMasterDetail({ reference, onDataChanged }: StaysMasterDetailProps) {
  const { showError, showSuccess } = useToast();
  const [selectedStayId, setSelectedStayId] = useState<number | null>(reference.stays[0]?.id ?? null);
  const [details, setDetails] = useState<StayDetails | null>(null);
  const [totalCost, setTotalCost] = useState<string | null>(null);
  const [isLoadingDetails, setIsLoadingDetails] = useState(false);
  const [activeModal, setActiveModal] = useState<ActiveModal>(null);
  const [isPending, setIsPending] = useState(false);
  const [deletingService, setDeletingService] = useState<ProvidedService | null>(null);

  const [stayForm, setStayForm] = useState({ client_id: '', hotel_id: '', room_id: '', actual_check_in: todayIso(), guests_count: '1', days_count: '1' });
  const [checkoutDate, setCheckoutDate] = useState(todayIso());
  const [serviceForm, setServiceForm] = useState({ service_id: '', quantity: '1', date: todayIso() });
  const [paymentForm, setPaymentForm] = useState({ payment_type_id: '', amount: '', date: todayIso() });

  const loadDetails = useCallback(async (id: number) => {
    setIsLoadingDetails(true);
    try {
      const [stayDetails, costResult] = await Promise.all([getStayDetails(id), getStayCost(id)]);
      setDetails(stayDetails);
      setTotalCost(costResult.total_cost);
    } catch (error) {
      showError(error);
      setDetails(null);
      setTotalCost(null);
    } finally {
      setIsLoadingDetails(false);
    }
  }, [showError]);

  useEffect(() => {
    if (selectedStayId !== null) {
      void loadDetails(selectedStayId);
    }
  }, [selectedStayId, loadDetails]);

  const refreshAfterChange = async () => {
    await onDataChanged();
    if (selectedStayId !== null) {
      await loadDetails(selectedStayId);
    }
  };

  const handleCheckIn = async (event: FormEvent) => {
    event.preventDefault();
    setIsPending(true);
    try {
      const created = await createStay({
        client_id: Number(stayForm.client_id),
        room_id: Number(stayForm.room_id),
        actual_check_in: stayForm.actual_check_in,
        guests_count: Number(stayForm.guests_count),
        days_count: Number(stayForm.days_count),
      });
      showSuccess('Заселение оформлено', `Создано проживание № ${created.id}`);
      setActiveModal(null);
      await onDataChanged();
      setSelectedStayId(created.id);
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const handleCheckout = async (event: FormEvent) => {
    event.preventDefault();
    if (!selectedStayId) return;
    setIsPending(true);
    try {
      await updateStay(selectedStayId, { actual_check_out: checkoutDate });
      showSuccess('Выселение оформлено');
      setActiveModal(null);
      await refreshAfterChange();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const handleAddService = async (event: FormEvent) => {
    event.preventDefault();
    if (!selectedStayId) return;
    setIsPending(true);
    try {
      await createProvidedService({
        stay_id: selectedStayId,
        service_id: Number(serviceForm.service_id),
        quantity: Number(serviceForm.quantity),
        date: serviceForm.date,
      });
      showSuccess('Услуга добавлена гостю');
      setActiveModal(null);
      await refreshAfterChange();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const handleDeleteService = async () => {
    if (!deletingService) return;
    setIsPending(true);
    try {
      await deleteProvidedService(deletingService.id);
      showSuccess('Запись об услуге удалена');
      setDeletingService(null);
      await refreshAfterChange();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const handleAddPayment = async (event: FormEvent) => {
    event.preventDefault();
    if (!selectedStayId) return;
    setIsPending(true);
    try {
      await createPayment({
        stay_id: selectedStayId,
        payment_type_id: Number(paymentForm.payment_type_id),
        amount: Number(paymentForm.amount),
        date: paymentForm.date,
      });
      showSuccess('Платёж успешно проведён');
      setActiveModal(null);
      await refreshAfterChange();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const serviceColumns: Array<TableColumn<ProvidedService>> = [
    { key: 'name', title: 'Услуга', render: (row) => reference.serviceName(row.service_id) },
    { key: 'quantity', title: 'Количество', render: (row) => row.quantity },
    { key: 'date', title: 'Дата оказания', render: (row) => formatDate(row.date) },
    {
      key: 'actions',
      title: 'Действия',
      render: (row) => (
        <button type="button" className="btn btn--danger-soft btn--sm" onClick={() => setDeletingService(row)}>
          Удалить
        </button>
      ),
    },
  ];

  const paymentColumns: Array<TableColumn<Payment>> = [
    { key: 'type', title: 'Способ оплаты', render: (row) => reference.paymentTypeName(row.payment_type_id) },
    { key: 'amount', title: 'Сумма', render: (row) => formatMoney(row.amount) },
    { key: 'date', title: 'Дата операции', render: (row) => formatDate(row.date) },
  ];

  const paidTotal = details?.payments.reduce((sum, payment) => sum + Number(payment.amount), 0) ?? 0;
  const costValue = totalCost !== null ? Number(totalCost) : null;
  const remaining = costValue !== null ? Math.max(0, costValue - paidTotal) : null;

  return (
    <div className="master-grid">
      <div>
        <div className="section-toolbar" style={{ marginBottom: '0.75rem' }}>
          <h2 className="section-toolbar__title">Проживания</h2>
          <button
            type="button"
            className="btn btn--primary btn--sm"
            onClick={() => {
              setStayForm({ client_id: '', hotel_id: '', room_id: '', actual_check_in: todayIso(), guests_count: '1', days_count: '1' });
              setActiveModal('check-in');
            }}
          >
            Заселить гостя
          </button>
        </div>
        <div className="master-list">
          {reference.stays.map((stay) => (
            <button
              key={stay.id}
              type="button"
              className={`master-item${selectedStayId === stay.id ? ' master-item--active' : ''}`}
              onClick={() => setSelectedStayId(stay.id)}
            >
              <span className="master-item__title">№ {stay.id} · {reference.clientName(stay.client_id)}</span>
              <span className="master-item__meta">
                Комн. {reference.rooms.find((r) => r.id === stay.room_id)?.room_number ?? stay.room_id} · заезд {formatDate(stay.actual_check_in)}
                {stay.actual_check_out ? ` · выезд ${formatDate(stay.actual_check_out)}` : ' · проживает'}
              </span>
            </button>
          ))}
        </div>
      </div>

      <div>
        {isLoadingDetails ? (
          <div className="table-state"><div className="spinner" aria-hidden="true" /><span>Загрузка проживания...</span></div>
        ) : details ? (
          <>
            <div className="section-toolbar">
              <div>
                <h2 className="section-toolbar__title">Проживание № {details.id}: {reference.clientName(details.client_id)}</h2>
                <p className="form-hint">
                  Комната: {reference.roomLabel(details.room_id)} · Гостей: {details.guests_count ?? '—'} · Ночей: {details.days_count ?? '—'}
                  <br />
                  Заезд: {formatDate(details.actual_check_in)} · Выезд: {details.actual_check_out ? formatDate(details.actual_check_out) : 'ещё не выселен'}
                </p>
              </div>
              <button
                type="button"
                className="btn btn--secondary"
                onClick={() => {
                  setCheckoutDate(todayIso());
                  setActiveModal('checkout');
                }}
              >
                Оформить выселение
              </button>
            </div>

            {costValue !== null && (
              <div className="result-box">
                <div className="form-grid">
                  <div>
                    <div className="form-hint">Общая стоимость (ночи и услуги)</div>
                    <div className="result-highlight">{formatMoney(costValue)}</div>
                  </div>
                  <div>
                    <div className="form-hint">Уже оплачено</div>
                    <div style={{ fontSize: '1.1rem', fontWeight: 600 }}>{formatMoney(paidTotal)}</div>
                  </div>
                  <div>
                    <div className="form-hint">Остаток к оплате</div>
                    <div style={{ fontSize: '1.1rem', fontWeight: 700 }}>{formatMoney(remaining)}</div>
                  </div>
                </div>
              </div>
            )}

            <div className="section-toolbar" style={{ marginTop: '1.25rem' }}>
              <h3 style={{ margin: 0, fontSize: '1rem' }}>Оказанные услуги</h3>
              <button
                type="button"
                className="btn btn--secondary btn--sm"
                onClick={() => {
                  setServiceForm({ service_id: '', quantity: '1', date: todayIso() });
                  setActiveModal('service');
                }}
              >
                Добавить услугу
              </button>
            </div>
            <DataTable columns={serviceColumns} rows={details.provided_services} rowKey={(row) => row.id} emptyText="В рамках проживания услуги ещё не оказывались" />

            <div className="section-toolbar" style={{ marginTop: '1.5rem' }}>
              <h3 style={{ margin: 0, fontSize: '1rem' }}>Платежи</h3>
              <button
                type="button"
                className="btn btn--secondary btn--sm"
                onClick={() => {
                  setPaymentForm({ payment_type_id: '', amount: '', date: todayIso() });
                  setActiveModal('payment');
                }}
              >
                Провести оплату
              </button>
            </div>
            <DataTable columns={paymentColumns} rows={details.payments} rowKey={(row) => row.id} emptyText="Платежей по проживанию пока нет" />
          </>
        ) : (
          <div className="table-state">Выберите проживание в списке слева или оформите новое заселение</div>
        )}
      </div>

      <Modal isOpen={activeModal === 'check-in'} title="Оформление нового заселения" onClose={() => setActiveModal(null)}>
        <form onSubmit={(event) => void handleCheckIn(event)}>
          <SelectField
            id="stay-client"
            label="Клиент"
            required
            value={stayForm.client_id}
            onChange={(e) => setStayForm({ ...stayForm, client_id: e.target.value })}
            options={reference.clients.map((c) => ({ value: c.id, label: `${c.full_name}${c.passport ? ` (${c.passport})` : ''}` }))}
          />
          <SelectField
            id="stay-hotel"
            label="Гостиница"
            hint="Сужает список номеров до выбранной гостиницы"
            value={stayForm.hotel_id}
            onChange={(e) => setStayForm({ ...stayForm, hotel_id: e.target.value, room_id: '' })}
            placeholder="Все гостиницы"
            options={reference.hotels.map((h) => ({ value: h.id, label: h.name }))}
          />
          <SelectField
            id="stay-room"
            label="Номер комнаты"
            required
            value={stayForm.room_id}
            onChange={(e) => setStayForm({ ...stayForm, room_id: e.target.value })}
            options={reference.rooms
              .filter((r) => !stayForm.hotel_id || reference.roomHotelId(r) === Number(stayForm.hotel_id))
              .map((r) => ({ value: r.id, label: `${reference.roomLabel(r.id)} · ${reference.roomTypeName(r.room_type_id)}` }))}
          />
          <div className="form-grid">
            <TextField id="stay-check-in" label="Дата заезда" type="date" required value={stayForm.actual_check_in} onChange={(e) => setStayForm({ ...stayForm, actual_check_in: e.target.value })} />
            <TextField id="stay-guests" label="Количество гостей" type="number" min={1} required hint="Не более вместимости номера" value={stayForm.guests_count} onChange={(e) => setStayForm({ ...stayForm, guests_count: e.target.value })} />
          </div>
          <TextField id="stay-days" label="Количество оплачиваемых ночей" type="number" min={1} required value={stayForm.days_count} onChange={(e) => setStayForm({ ...stayForm, days_count: e.target.value })} />
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setActiveModal(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Оформление...' : 'Заселить'}</button>
          </div>
        </form>
      </Modal>

      <Modal isOpen={activeModal === 'checkout'} title="Оформление выселения" onClose={() => setActiveModal(null)}>
        <form onSubmit={(event) => void handleCheckout(event)}>
          <TextField id="stay-checkout" label="Фактическая дата выезда" type="date" required value={checkoutDate} onChange={(e) => setCheckoutDate(e.target.value)} />
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setActiveModal(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Сохранение...' : 'Выселить'}</button>
          </div>
        </form>
      </Modal>

      <Modal isOpen={activeModal === 'service'} title="Добавление оказанной услуги" onClose={() => setActiveModal(null)}>
        <form onSubmit={(event) => void handleAddService(event)}>
          <SelectField
            id="provided-service"
            label="Услуга"
            required
            value={serviceForm.service_id}
            onChange={(e) => setServiceForm({ ...serviceForm, service_id: e.target.value })}
            options={reference.services.map((s) => ({ value: s.id, label: s.unit ? `${s.name} (${s.unit})` : s.name }))}
          />
          <div className="form-grid">
            <TextField id="provided-quantity" label="Количество единиц" type="number" min={1} required value={serviceForm.quantity} onChange={(e) => setServiceForm({ ...serviceForm, quantity: e.target.value })} />
            <TextField id="provided-date" label="Дата оказания" type="date" required hint="Должна попадать в период проживания" value={serviceForm.date} onChange={(e) => setServiceForm({ ...serviceForm, date: e.target.value })} />
          </div>
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setActiveModal(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Сохранение...' : 'Добавить'}</button>
          </div>
        </form>
      </Modal>

      <Modal isOpen={activeModal === 'payment'} title="Регистрация платежа" onClose={() => setActiveModal(null)}>
        <form onSubmit={(event) => void handleAddPayment(event)}>
          <SelectField
            id="payment-type"
            label="Способ оплаты"
            required
            value={paymentForm.payment_type_id}
            onChange={(e) => setPaymentForm({ ...paymentForm, payment_type_id: e.target.value })}
            options={reference.paymentTypes.map((p) => ({ value: p.id, label: p.name }))}
          />
          <div className="form-grid">
            <TextField
              id="payment-amount"
              label="Сумма платежа, ₽"
              type="number"
              step={0.01}
              required
              hint={remaining !== null ? `Остаток к оплате: ${formatMoney(remaining)}. Для возврата укажите отрицательную сумму` : 'Для возврата укажите отрицательную сумму'}
              value={paymentForm.amount}
              onChange={(e) => setPaymentForm({ ...paymentForm, amount: e.target.value })}
            />
            <TextField id="payment-date" label="Дата операции" type="date" required value={paymentForm.date} onChange={(e) => setPaymentForm({ ...paymentForm, date: e.target.value })} />
          </div>
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setActiveModal(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Проведение...' : 'Провести платёж'}</button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        isOpen={deletingService !== null}
        title="Удаление оказанной услуги"
        message={`Удалить запись об услуге «${deletingService ? reference.serviceName(deletingService.service_id) : ''}»?`}
        confirmLabel="Удалить"
        isPending={isPending}
        onConfirm={() => void handleDeleteService()}
        onClose={() => setDeletingService(null)}
      />
    </div>
  );
}
