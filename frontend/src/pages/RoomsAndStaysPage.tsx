import { useAuth } from '../context/auth-context';
import { useReferenceData } from '../hooks/useReferenceData';
import '../styles/forms.css';
import { RoomTypesMasterDetail } from './accommodation/RoomTypesMasterDetail';
import { StaysMasterDetail } from './accommodation/StaysMasterDetail';

interface RoomsAndStaysPageProps {
  mode: 'rooms' | 'stays';
}

export function RoomsAndStaysPage({ mode }: RoomsAndStaysPageProps) {
  const { user } = useAuth();
  const { reference, isLoading, reload } = useReferenceData();

  const isRoomsMode = mode === 'rooms';

  return (
    <>
      <div className="page-header">
        <h1>{isRoomsMode ? 'Номера и тарифы' : 'Заселение и услуги'}</h1>
        <p>
          {isRoomsMode
            ? 'Мастер-детальная форма: выберите тип номера слева, чтобы увидеть связанные номера и тарифы, а также добавить или изменить номер.'
            : 'Мастер-детальная форма: выберите проживание слева, чтобы управлять оказанными услугами и платежами, оформить заселение или выселение.'}
        </p>
      </div>
      <div className="page-card">
        {isLoading || !reference ? (
          <div className="table-state"><div className="spinner" aria-hidden="true" /><span>Загрузка данных...</span></div>
        ) : isRoomsMode ? (
          <RoomTypesMasterDetail reference={reference} isAdmin={user?.role === 'admin'} onDataChanged={reload} />
        ) : (
          <StaysMasterDetail reference={reference} onDataChanged={reload} />
        )}
      </div>
    </>
  );
}
