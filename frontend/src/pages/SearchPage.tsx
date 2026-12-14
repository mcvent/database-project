import { useState } from 'react';
import type { FormEvent, ReactNode } from 'react';
import { searchBookings, searchReviews } from '../api/search';
import { DataTable } from '../components/ui/DataTable';
import type { TableColumn } from '../components/ui/DataTable';
import { TextField } from '../components/ui/FormControls';
import { useToast } from '../context/toast-context';
import type { BookingSearchFilters, BookingSearchItem, ReviewSearchItem } from '../types/search';
import { formatDate, formatMoney } from '../utils/format';
import '../styles/forms.css';

function highlightMatches(text: string, query: string): ReactNode {
  const words = query.trim().split(/\s+/).filter((word) => word.length >= 2);
  if (words.length === 0) return text;
  const escaped = words.map((word) => word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  const parts = text.split(new RegExp(`(${escaped.join('|')})`, 'gi'));
  return parts.map((part, index) =>
    index % 2 === 1 ? <mark key={index} className="search-highlight">{part}</mark> : part,
  );
}

export function SearchPage() {
  const { showError, showInfo } = useToast();
  const [filters, setFilters] = useState<BookingSearchFilters>({});
  const [results, setResults] = useState<BookingSearchItem[]>([]);
  const [hasSearched, setHasSearched] = useState(false);
  const [isSearching, setIsSearching] = useState(false);
  const [reviewQuery, setReviewQuery] = useState('');
  const [reviews, setReviews] = useState<ReviewSearchItem[]>([]);
  const [hasSearchedReviews, setHasSearchedReviews] = useState(false);
  const [isSearchingReviews, setIsSearchingReviews] = useState(false);

  const updateFilter = (key: keyof BookingSearchFilters, value: string) => {
    setFilters((current) => ({ ...current, [key]: value }));
  };

  const handleSearch = async (event: FormEvent) => {
    event.preventDefault();
    setIsSearching(true);
    try {
      const payload: BookingSearchFilters = {
        client_name: filters.client_name?.trim() || undefined,
        hotel_name: filters.hotel_name?.trim() || undefined,
        status_name: filters.status_name?.trim() || undefined,
        check_in_from: filters.check_in_from || undefined,
        check_out_to: filters.check_out_to || undefined,
        room_number: filters.room_number?.trim() || undefined,
        min_payment_amount: filters.min_payment_amount !== undefined ? Number(filters.min_payment_amount) : undefined,
      };
      const items = await searchBookings(payload);
      setResults(items);
      setHasSearched(true);
      showInfo('Поиск завершён', `Найдено записей: ${items.length}`);
    } catch (error) {
      showError(error);
    } finally {
      setIsSearching(false);
    }
  };

  const handleReviewSearch = async (event: FormEvent) => {
    event.preventDefault();
    if (!reviewQuery.trim()) return;
    setIsSearchingReviews(true);
    try {
      const items = await searchReviews(reviewQuery.trim());
      setReviews(items);
      setHasSearchedReviews(true);
    } catch (error) {
      showError(error);
    } finally {
      setIsSearchingReviews(false);
    }
  };

  const resultColumns: Array<TableColumn<BookingSearchItem>> = [
    { key: 'id', title: 'Код брони', render: (row) => row.booking_id },
    { key: 'client', title: 'Клиент', render: (row) => <><strong>{row.client_name}</strong><br /><span className="form-hint">{row.client_phone ?? 'Телефон не указан'}</span></> },
    { key: 'hotel', title: 'Гостиница', render: (row) => row.hotel_name },
    { key: 'room-type', title: 'Тип номера', render: (row) => row.room_type_name },
    { key: 'status', title: 'Статус', render: (row) => row.status_name },
    { key: 'dates', title: 'Плановые даты', render: (row) => `${formatDate(row.check_in_date)} — ${formatDate(row.check_out_date)}` },
    { key: 'room', title: 'Комната', render: (row) => row.room_number ?? '—' },
    { key: 'paid', title: 'Сумма оплат и предоплат', render: (row) => formatMoney(row.total_paid) },
  ];

  return (
    <>
      <div className="page-header">
        <h1>Поиск по базе данных</h1>
        <p>Сводный поиск карточек «Клиент — Бронь — Отель — Статус — Проживание» и полнотекстовый поиск по отзывам гостей.</p>
      </div>

      <div className="page-card" style={{ marginBottom: '1.25rem' }}>
        <h2 className="section-toolbar__title" style={{ marginBottom: '1rem' }}>Поиск по соединённым таблицам</h2>
        <form onSubmit={(event) => void handleSearch(event)}>
          <div className="form-grid">
            <TextField id="search-client" label="ФИО клиента" placeholder="Например, Иванов" value={filters.client_name ?? ''} onChange={(e) => updateFilter('client_name', e.target.value)} />
            <TextField id="search-hotel" label="Название гостиницы" placeholder="Например, Гранд" value={filters.hotel_name ?? ''} onChange={(e) => updateFilter('hotel_name', e.target.value)} />
            <TextField id="search-status" label="Статус бронирования" placeholder="Например, Ожидание" value={filters.status_name ?? ''} onChange={(e) => updateFilter('status_name', e.target.value)} />
            <TextField id="search-room" label="Номер комнаты" placeholder="Например, 101" value={filters.room_number ?? ''} onChange={(e) => updateFilter('room_number', e.target.value)} />
            <TextField id="search-date-from" label="Заезд начиная с даты" type="date" value={filters.check_in_from ?? ''} onChange={(e) => updateFilter('check_in_from', e.target.value)} />
            <TextField id="search-date-to" label="Выезд не позже даты" type="date" value={filters.check_out_to ?? ''} onChange={(e) => updateFilter('check_out_to', e.target.value)} />
            <TextField id="search-min-paid" label="Минимальная сумма оплат, ₽" type="number" min={0} step={0.01} hint="Учитываются платежи и предоплаты по брони" value={filters.min_payment_amount ?? ''} onChange={(e) => updateFilter('min_payment_amount', e.target.value)} />
          </div>
          <div className="section-toolbar__actions">
            <button type="submit" className="btn btn--primary" disabled={isSearching}>
              {isSearching ? 'Выполняется поиск...' : 'Найти бронирования'}
            </button>
            <button
              type="button"
              className="btn btn--secondary"
              onClick={() => {
                setFilters({});
                setResults([]);
                setHasSearched(false);
              }}
            >
              Сбросить фильтры
            </button>
          </div>
        </form>
        <div style={{ marginTop: '1.5rem' }}>
          <DataTable
            columns={resultColumns}
            rows={results}
            rowKey={(row) => row.booking_id}
            isLoading={isSearching}
            emptyText={hasSearched ? 'По заданным условиям ничего не найдено' : 'Задайте параметры и нажмите «Найти бронирования»'}
          />
        </div>
      </div>

      <div className="page-card">
        <h2 className="section-toolbar__title" style={{ marginBottom: '0.375rem' }}>Полнотекстовый поиск по отзывам гостей</h2>
        <p className="form-hint" style={{ marginBottom: '1rem' }}>Поиск по русскоязычному тексту с учётом формы слов. Попробуйте ввести «бассейн» или «завтрак».</p>
        <form onSubmit={(event) => void handleReviewSearch(event)}>
          <div className="form-grid">
            <TextField id="review-query" label="Ключевое слово или фраза" required placeholder="Например, бассейн" value={reviewQuery} onChange={(e) => setReviewQuery(e.target.value)} />
          </div>
          <button type="submit" className="btn btn--primary" disabled={isSearchingReviews}>
            {isSearchingReviews ? 'Поиск отзывов...' : 'Найти отзывы'}
          </button>
        </form>

        {hasSearchedReviews && (
          <div style={{ marginTop: '1.5rem' }}>
            {reviews.length > 0 ? (
              <div className="review-list">
                {reviews.map((review) => (
                  <article key={review.id} className="review-card">
                    <div className="review-card__head">
                      <span>{review.client_name}</span>
                      <span className="review-card__stars" aria-label={`Оценка ${review.rating ?? 0} из 5`}>
                        {review.rating ? `${'★'.repeat(review.rating)}${'☆'.repeat(5 - review.rating)} (${review.rating} из 5)` : 'Без оценки'}
                      </span>
                    </div>
                    <p style={{ margin: 0 }}>{highlightMatches(review.text ?? '', reviewQuery)}</p>
                    <div className="review-card__meta">Проживание № {review.stay_id} · Дата отзыва: {formatDate(review.date)}</div>
                  </article>
                ))}
              </div>
            ) : (
              <div className="table-state">Отзывы по запросу «{reviewQuery}» не найдены</div>
            )}
          </div>
        )}
      </div>
    </>
  );
}
