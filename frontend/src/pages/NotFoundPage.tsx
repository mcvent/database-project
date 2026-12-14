import { Link } from 'react-router-dom';

export function NotFoundPage() {
  return (
    <div className="page-card" style={{ maxWidth: 560 }}>
      <h1>Страница не найдена</h1>
      <p style={{ color: 'var(--color-text-muted)' }}>
        Возможно, адрес был введён с ошибкой или раздел был перемещён.
      </p>
      <Link to="/" className="btn btn--primary">
        Вернуться на панель управления
      </Link>
    </div>
  );
}
