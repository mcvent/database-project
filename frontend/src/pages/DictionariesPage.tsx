import { useState } from 'react';
import { Tabs } from '../components/ui/Tabs';
import { useAuth } from '../context/auth-context';
import '../styles/forms.css';
import { HotelsPanel } from './dictionaries/HotelsPanel';
import { PaymentTypesPanel } from './dictionaries/PaymentTypesPanel';
import { PricelistPanel } from './dictionaries/PricelistPanel';
import { RoomRatesPanel } from './dictionaries/RoomRatesPanel';
import { RoomTypesPanel } from './dictionaries/RoomTypesPanel';
import { ServiceRatesPanel } from './dictionaries/ServiceRatesPanel';
import { ServicesPanel } from './dictionaries/ServicesPanel';
import { SimpleDictionaryPanel } from './dictionaries/SimpleDictionaryPanel';

type DictionaryTab = 'hotels' | 'statuses' | 'services' | 'payment-types' | 'positions' | 'room-types' | 'room-rates' | 'service-rates' | 'pricelist';

const TABS: Array<{ value: DictionaryTab; label: string }> = [
  { value: 'hotels', label: 'Гостиницы' },
  { value: 'statuses', label: 'Статусы бронирования' },
  { value: 'services', label: 'Услуги' },
  { value: 'payment-types', label: 'Способы оплаты' },
  { value: 'positions', label: 'Должности' },
  { value: 'room-types', label: 'Типы номеров' },
  { value: 'room-rates', label: 'Тарифы номеров' },
  { value: 'service-rates', label: 'Тарифы услуг' },
  { value: 'pricelist', label: 'Актуальный прейскурант' },
];

export function DictionariesPage() {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState<DictionaryTab>('hotels');
  const isAdmin = user?.role === 'admin';

  return (
    <>
      <div className="page-header">
        <h1>Справочники и тарифы</h1>
        <p>
          {isAdmin
            ? 'Режим администратора: доступно добавление, редактирование и удаление записей всех справочников.'
            : 'Режим сотрудника: доступен просмотр рабочих полей справочников и актуальных цен.'}
        </p>
      </div>
      <Tabs items={TABS} activeValue={activeTab} onChange={setActiveTab} ariaLabel="Разделы справочников" />
      <div className="page-card">
        {activeTab === 'hotels' && <HotelsPanel isAdmin={isAdmin} />}
        {activeTab === 'statuses' && (
          <SimpleDictionaryPanel
            endpoint="booking-statuses"
            title="Статусы бронирования"
            itemLabel="Статус"
            hint="Системный статус «Отменена заказчиком» используется триггером возврата предоплаты — не переименовывайте его."
            isAdmin={isAdmin}
          />
        )}
        {activeTab === 'services' && <ServicesPanel isAdmin={isAdmin} />}
        {activeTab === 'payment-types' && <PaymentTypesPanel isAdmin={isAdmin} />}
        {activeTab === 'positions' && (
          <SimpleDictionaryPanel
            endpoint="positions"
            title="Должности сотрудников"
            itemLabel="Должность"
            isAdmin={isAdmin}
          />
        )}
        {activeTab === 'room-types' && <RoomTypesPanel isAdmin={isAdmin} />}
        {activeTab === 'room-rates' && <RoomRatesPanel isAdmin={isAdmin} />}
        {activeTab === 'service-rates' && <ServiceRatesPanel isAdmin={isAdmin} />}
        {activeTab === 'pricelist' && <PricelistPanel />}
      </div>
    </>
  );
}
