import { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Tabs } from '../components/ui/Tabs';
import { useAuth } from '../context/auth-context';
import { useReferenceData } from '../hooks/useReferenceData';
import '../styles/forms.css';
import { RoomTypesMasterDetail } from './accommodation/RoomTypesMasterDetail';
import { StaysMasterDetail } from './accommodation/StaysMasterDetail';

type AccommodationTab = 'room-types' | 'stays';

export function RoomsAndStaysPage() {
  const { user } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const initialTab: AccommodationTab = searchParams.get('tab') === 'stays' ? 'stays' : 'room-types';
  const [activeTab, setActiveTab] = useState<AccommodationTab>(initialTab);
  const { reference, isLoading, reload } = useReferenceData();

  const handleTabChange = (tab: AccommodationTab) => {
    setActiveTab(tab);
    setSearchParams(tab === 'stays' ? { tab: 'stays' } : {}, { replace: true });
  };

  return (
    <>
      <div className="page-header">
        <h1>Номера и проживания</h1>
        <p>Мастер-детальные формы: связанные номера и тарифы по типу номера, а также услуги и платежи по проживанию.</p>
      </div>
      <Tabs
        items={[
          { value: 'room-types', label: 'Типы номеров → Номера и тарифы' },
          { value: 'stays', label: 'Проживания → Услуги и платежи' },
        ]}
        activeValue={activeTab}
        onChange={handleTabChange}
        ariaLabel="Режим мастер-детальной формы"
      />
      <div className="page-card">
        {isLoading || !reference ? (
          <div className="table-state"><div className="spinner" aria-hidden="true" /><span>Загрузка данных...</span></div>
        ) : activeTab === 'room-types' ? (
          <RoomTypesMasterDetail reference={reference} isAdmin={user?.role === 'admin'} onDataChanged={reload} />
        ) : (
          <StaysMasterDetail reference={reference} onDataChanged={reload} />
        )}
      </div>
    </>
  );
}
