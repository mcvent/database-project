import { useEffect, useState } from 'react';
import { getHotels } from '../api/hotels';
import { getCurrentGuests } from '../api/reports';
import { useAuth } from '../context/auth-context';
import { useToast } from '../context/toast-context';
import '../styles/dashboard.css';

export function DashboardPage() {
  const { user } = useAuth();
  const { showError } = useToast();
  const [hotelsCount, setHotelsCount] = useState<number | null>(null);
  const [guestsCount, setGuestsCount] = useState<number | null>(null);

  const isAdmin = user?.role === 'admin';
  const displayName = user?.name?.trim() || user?.username || '';

  useEffect(() => {
    let isMounted = true;

    async function loadSummary() {
      try {
        const [hotels, guests] = await Promise.all([getHotels(), getCurrentGuests()]);
        if (isMounted) {
          setHotelsCount(hotels.length);
          setGuestsCount(guests.length);
        }
      } catch (error) {
        if (isMounted) {
          showError(error);
        }
      }
    }

    void loadSummary();
    return () => {
      isMounted = false;
    };
  }, [showError]);

  return (
    <>
      <div className="page-header">
        <h1>Панель управления</h1>
        <p>Здравствуйте, {displayName}! Краткая сводка по работе гостиничного комплекса.</p>
      </div>

      <div className="stats-grid">
        <div className="page-card stat-card">
          <div className="stat-card__label">Гостиниц в системе</div>
          <div className="stat-card__value">{hotelsCount ?? '...'}</div>
          <p className="stat-card__hint">Подключённые объекты размещения</p>
        </div>
        <div className="page-card stat-card">
          <div className="stat-card__label">Гостей проживает сейчас</div>
          <div className="stat-card__value">{guestsCount ?? '...'}</div>
          <p className="stat-card__hint">Актуальные заселения на текущий момент</p>
        </div>
        <div className="page-card stat-card">
          <div className="stat-card__label">Ваш режим работы</div>
          <div className="stat-card__value" style={{ fontSize: '1.3rem' }}>
            {isAdmin ? 'Режим администратора' : 'Режим сотрудника'}
          </div>
          <p className="stat-card__hint">Учётная запись: {user?.username}</p>
        </div>
      </div>

      <div className="page-card">
        <h2>Доступные возможности</h2>
        {isAdmin ? (
          <ul className="mode-list">
            <li>Управление справочниками гостиниц, типов номеров, услуг и тарифов.</li>
            <li>Оформление бронирований, заселение гостей и контроль платежей.</li>
            <li>Начисление бонусных баллов, обновление отчёта загрузки и управление пользователями.</li>
          </ul>
        ) : (
          <ul className="mode-list">
            <li>Оформление и отмена бронирований через рабочие формы ввода.</li>
            <li>Заселение и выселение гостей, учёт оказанных услуг и платежей.</li>
            <li>Просмотр доступных номеров, текущих гостей и экранных отчётов.</li>
          </ul>
        )}
      </div>
    </>
  );
}
