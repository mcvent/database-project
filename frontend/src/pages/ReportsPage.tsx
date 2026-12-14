import { useCallback, useEffect, useState } from 'react';
import type { FormEvent, ReactNode } from 'react';
import { accrueBonuses, getAvailableRooms, getClientCategory, getCurrentGuests, getHotelLoad, getStayCost, getStayInvoice, refreshHotelLoad } from '../api/reports';
import { DataTable } from '../components/ui/DataTable';
import type { TableColumn } from '../components/ui/DataTable';
import { SelectField, TextField } from '../components/ui/FormControls';
import { useAuth } from '../context/auth-context';
import { useToast } from '../context/toast-context';
import { useReferenceData } from '../hooks/useReferenceData';
import type { AvailableRoomItem, ClientCategoryResponse, CurrentGuestItem, HotelLoadItem, StayInvoiceItem } from '../types/report';
import { formatDate, formatMoney, formatNumber, shiftIsoDate, todayIso } from '../utils/format';
import '../styles/forms.css';

function ReportCard({ title, description, children }: { title: string; description: string; children: ReactNode }) {
  return (
    <section className="page-card report-card">
      <h2>{title}</h2>
      <p className="report-card__desc">{description}</p>
      {children}
    </section>
  );
}

export function ReportsPage() {
  const { user } = useAuth();
  const { showError, showSuccess } = useToast();
  const { reference, isLoading } = useReferenceData();
  const isAdmin = user?.role === 'admin';

  const [costStayId, setCostStayId] = useState('');
  const [totalCost, setTotalCost] = useState<string | null>(null);
  const [invoiceStayId, setInvoiceStayId] = useState('');
  const [invoice, setInvoice] = useState<StayInvoiceItem[] | null>(null);
  const [categoryClientId, setCategoryClientId] = useState('');
  const [vipThreshold, setVipThreshold] = useState('5');
  const [goldThreshold, setGoldThreshold] = useState('3');
  const [categoryResult, setCategoryResult] = useState<ClientCategoryResponse | null>(null);
  const [hotelId, setHotelId] = useState('');
  const [checkIn, setCheckIn] = useState(todayIso());
  const [checkOut, setCheckOut] = useState(shiftIsoDate(3));
  const [availableRooms, setAvailableRooms] = useState<AvailableRoomItem[] | null>(null);
  const [currentGuests, setCurrentGuests] = useState<CurrentGuestItem[] | null>(null);
  const [hotelLoad, setHotelLoad] = useState<HotelLoadItem[] | null>(null);
  const [isRefreshingLoad, setIsRefreshingLoad] = useState(false);
  const [bonusPercent, setBonusPercent] = useState('5');
  const [bonusResult, setBonusResult] = useState<number | null>(null);
  const [pendingAction, setPendingAction] = useState<string | null>(null);

  const stayOptions = (reference?.stays ?? []).map((stay) => ({ value: stay.id, label: reference?.stayLabel(stay.id) ?? `№ ${stay.id}` }));
  const clientOptions = (reference?.clients ?? []).map((client) => ({ value: client.id, label: client.full_name }));
  const hotelOptions = (reference?.hotels ?? []).map((hotel) => ({ value: hotel.id, label: hotel.name }));

  const loadGuestsAndLoad = useCallback(async () => {
    try {
      const [guests, load] = await Promise.all([getCurrentGuests(), getHotelLoad()]);
      setCurrentGuests(guests);
      setHotelLoad(load);
    } catch (error) {
      showError(error);
    }
  }, [showError]);

  useEffect(() => {
    void loadGuestsAndLoad();
  }, [loadGuestsAndLoad]);

  const runAction = async (key: string, action: () => Promise<void>) => {
    setPendingAction(key);
    try {
      await action();
    } catch (error) {
      showError(error);
    } finally {
      setPendingAction(null);
    }
  };

  const invoiceColumns: Array<TableColumn<StayInvoiceItem>> = [
    { key: 'name', title: 'Услуга', render: (row) => row.service_name },
    { key: 'qty', title: 'Кол-во', render: (row) => row.quantity },
    { key: 'price', title: 'Цена', render: (row) => formatMoney(row.price) },
    { key: 'total', title: 'Сумма', render: (row) => formatMoney(row.total) },
  ];

  const roomColumns: Array<TableColumn<AvailableRoomItem>> = [
    { key: 'number', title: 'Комната', render: (row) => row.room_number },
    { key: 'type', title: 'Тип номера', render: (row) => row.room_type_name },
    { key: 'capacity', title: 'Вместимость', render: (row) => row.capacity },
    { key: 'price', title: 'Цена за ночь', render: (row) => formatMoney(row.price_per_night) },
  ];

  const guestColumns: Array<TableColumn<CurrentGuestItem>> = [
    { key: 'hotel', title: 'Гостиница', render: (row) => row.hotel_name },
    { key: 'room', title: 'Комната', render: (row) => row.room_number },
    { key: 'client', title: 'Гость', render: (row) => row.client_name },
    { key: 'phone', title: 'Телефон', render: (row) => row.client_phone ?? '—' },
    { key: 'dates', title: 'Заезд — выезд', render: (row) => `${formatDate(row.actual_check_in)} — ${formatDate(row.actual_check_out)}` },
  ];

  const loadColumns: Array<TableColumn<HotelLoadItem>> = [
    { key: 'hotel', title: 'Гостиница', render: (row) => row.hotel_name },
    { key: 'type', title: 'Тип номера', render: (row) => row.room_type_name },
    { key: 'stays', title: 'Проживаний', render: (row) => row.total_stays },
    { key: 'avg', title: 'Средняя длительность, сут.', render: (row) => formatNumber(row.avg_days) },
    { key: 'days', title: 'Всего суток', render: (row) => row.total_days ?? '—' },
  ];

  return (
    <>
      <div className="page-header">
        <h1>Отчёты</h1>
        <p>Экранные отчёты формируются хранимыми функциями и представлениями PostgreSQL без переноса расчётов на клиент.</p>
      </div>

      <div className="report-grid" style={{ marginBottom: '1.25rem' }}>
        <ReportCard title="Итоговая стоимость проживания" description="Функция считает стоимость ночей и всех оказанных услуг по актуальным тарифам.">
          <form
            onSubmit={(event: FormEvent) => {
              event.preventDefault();
              void runAction('cost', async () => {
                const result = await getStayCost(Number(costStayId));
                setTotalCost(result.total_cost);
              });
            }}
          >
            <SelectField id="cost-stay" label="Проживание" required value={costStayId} onChange={(e) => setCostStayId(e.target.value)} options={stayOptions} />
            <button type="submit" className="btn btn--primary" disabled={isLoading || pendingAction === 'cost'}>
              {pendingAction === 'cost' ? 'Расчёт...' : 'Рассчитать стоимость'}
            </button>
          </form>
          {totalCost !== null && (
            <div className="result-box">
              <div className="form-hint">Полная стоимость проживания и услуг</div>
              <div className="result-highlight">{formatMoney(totalCost)}</div>
            </div>
          )}
        </ReportCard>

        <ReportCard title="Детализация счёта за услуги" description="Позиции оказанных услуг с количеством, ценой за единицу и итоговой суммой.">
          <form
            onSubmit={(event: FormEvent) => {
              event.preventDefault();
              void runAction('invoice', async () => {
                setInvoice(await getStayInvoice(Number(invoiceStayId)));
              });
            }}
          >
            <SelectField id="invoice-stay" label="Проживание" required value={invoiceStayId} onChange={(e) => setInvoiceStayId(e.target.value)} options={stayOptions} />
            <button type="submit" className="btn btn--primary" disabled={isLoading || pendingAction === 'invoice'}>
              {pendingAction === 'invoice' ? 'Формирование...' : 'Сформировать счёт'}
            </button>
          </form>
          {invoice && (
            <div className="result-box">
              {invoice.length > 0 ? (
                <>
                  <DataTable columns={invoiceColumns} rows={invoice} rowKey={(row) => row.service_name} />
                  <p style={{ margin: '0.75rem 0 0', textAlign: 'right', fontWeight: 700 }}>
                    Итого: {formatMoney(invoice.reduce((sum, item) => sum + Number(item.total), 0))}
                  </p>
                </>
              ) : (
                <span className="form-hint">По выбранному проживанию услуги не оказывались</span>
              )}
            </div>
          )}
        </ReportCard>

        <ReportCard title="Категория лояльности клиента" description="Функция определяет категорию по количеству завершённых проживаний гостя.">
          <form
            onSubmit={(event: FormEvent) => {
              event.preventDefault();
              void runAction('category', async () => {
                setCategoryResult(await getClientCategory(Number(categoryClientId), Number(vipThreshold), Number(goldThreshold)));
              });
            }}
          >
            <SelectField id="category-client" label="Клиент" required value={categoryClientId} onChange={(e) => setCategoryClientId(e.target.value)} options={clientOptions} />
            <div className="form-grid">
              <TextField id="vip-threshold" label="Порог для высшей категории" type="number" min={1} required value={vipThreshold} onChange={(e) => setVipThreshold(e.target.value)} />
              <TextField id="gold-threshold" label="Порог для средней категории" type="number" min={1} required value={goldThreshold} onChange={(e) => setGoldThreshold(e.target.value)} />
            </div>
            <button type="submit" className="btn btn--primary" disabled={isLoading || pendingAction === 'category'}>
              {pendingAction === 'category' ? 'Проверка...' : 'Определить категорию'}
            </button>
          </form>
          {categoryResult && (
            <div className="result-box">
              <div className="form-hint">Категория клиента {reference?.clientName(categoryResult.client_id)}</div>
              <span className="role-badge role-badge--admin" style={{ fontSize: '1rem', marginTop: '0.35rem' }}>
                {categoryResult.category === 'VIP' ? 'Высшая категория (VIP)' : categoryResult.category === 'Gold' ? 'Золотая категория (Gold)' : 'Стандартная категория (Standard)'}
              </span>
            </div>
          )}
        </ReportCard>

        <ReportCard title="Свободные номера на даты" description="Подбор номеров выбранной гостиницы, свободных на период заезда и выезда.">
          <form
            onSubmit={(event: FormEvent) => {
              event.preventDefault();
              void runAction('rooms', async () => {
                setAvailableRooms(await getAvailableRooms(Number(hotelId), checkIn, checkOut));
              });
            }}
          >
            <SelectField id="available-hotel" label="Гостиница" required value={hotelId} onChange={(e) => setHotelId(e.target.value)} options={hotelOptions} />
            <div className="form-grid">
              <TextField id="available-check-in" label="Дата заезда" type="date" required value={checkIn} onChange={(e) => setCheckIn(e.target.value)} />
              <TextField id="available-check-out" label="Дата выезда" type="date" required value={checkOut} onChange={(e) => setCheckOut(e.target.value)} />
            </div>
            <button type="submit" className="btn btn--primary" disabled={isLoading || pendingAction === 'rooms'}>
              {pendingAction === 'rooms' ? 'Поиск...' : 'Найти свободные номера'}
            </button>
          </form>
          {availableRooms && (
            <div className="result-box">
              <DataTable columns={roomColumns} rows={availableRooms} rowKey={(row) => row.room_id} emptyText="На выбранные даты свободных номеров нет" />
            </div>
          )}
        </ReportCard>

        {isAdmin && (
          <ReportCard title="Начисление бонусных баллов" description="Только для администратора: массовое начисление баллов за завершённые проживания.">
            <form
              onSubmit={(event: FormEvent) => {
                event.preventDefault();
                void runAction('bonuses', async () => {
                  const result = await accrueBonuses(Number(bonusPercent));
                  setBonusResult(result.total_accrued_points);
                  showSuccess('Бонусы начислены', `Всего начислено баллов: ${result.total_accrued_points}`);
                });
              }}
            >
              <TextField id="bonus-percent" label="Процент начисления от стоимости проживания, %" type="number" min={0.1} max={100} step={0.1} required value={bonusPercent} onChange={(e) => setBonusPercent(e.target.value)} />
              <button type="submit" className="btn btn--primary" disabled={pendingAction === 'bonuses'}>
                {pendingAction === 'bonuses' ? 'Начисление...' : 'Начислить бонусные баллы'}
              </button>
            </form>
            {bonusResult !== null && (
              <div className="result-box">
                <div className="form-hint">Начислено баллов за последнюю операцию</div>
                <div className="result-highlight">{formatNumber(bonusResult)} б.</div>
              </div>
            )}
          </ReportCard>
        )}
      </div>

      <div className="page-card" style={{ marginBottom: '1.25rem' }}>
        <div className="section-toolbar">
          <div>
            <h2 className="section-toolbar__title">Текущие проживающие гости</h2>
            <p className="form-hint">Данные представления актуальных заселений на текущую дату</p>
          </div>
          <button type="button" className="btn btn--secondary" onClick={() => void loadGuestsAndLoad()}>
            Обновить список
          </button>
        </div>
        <DataTable columns={guestColumns} rows={currentGuests ?? []} rowKey={(row) => `${row.hotel_name}-${row.room_number}-${row.client_name}`} isLoading={currentGuests === null} />
      </div>

      <div className="page-card">
        <div className="section-toolbar">
          <div>
            <h2 className="section-toolbar__title">Загрузка гостиниц</h2>
            <p className="form-hint">Статистика из материализованного представления по типам номеров</p>
          </div>
          <div className="section-toolbar__actions">
            <button type="button" className="btn btn--secondary" onClick={() => void loadGuestsAndLoad()}>
              Показать отчёт
            </button>
            {isAdmin && (
              <button
                type="button"
                className="btn btn--primary"
                disabled={isRefreshingLoad}
                onClick={() => {
                  setIsRefreshingLoad(true);
                  void refreshHotelLoad()
                    .then((result) => {
                      showSuccess('Статистика обновлена', result.message);
                      return loadGuestsAndLoad();
                    })
                    .catch(showError)
                    .finally(() => setIsRefreshingLoad(false));
                }}
              >
                {isRefreshingLoad ? 'Обновление...' : 'Пересчитать статистику'}
              </button>
            )}
          </div>
        </div>
        <DataTable columns={loadColumns} rows={hotelLoad ?? []} rowKey={(row) => `${row.hotel_name}-${row.room_type_name}`} isLoading={hotelLoad === null} />
      </div>
    </>
  );
}
