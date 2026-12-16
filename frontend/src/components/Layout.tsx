import { useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/auth-context';
import { useToast } from '../context/toast-context';
import { ChangePasswordModal } from './ChangePasswordModal';
import '../styles/layout.css';

type IconName = 'dashboard' | 'bookings' | 'stays' | 'rooms' | 'clients' | 'reports' | 'search' | 'dictionaries' | 'users';

const ICON_PATHS: Record<IconName, string> = {
  dashboard: 'M3 12l9-9 9 9M5 10v10h5v-6h4v6h5V10',
  bookings: 'M8 2v4M16 2v4M3 10h18M5 4h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z',
  stays: 'M2 20h20M4 20V8a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v12M9 10h6',
  rooms: 'M3 21h18M5 21V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16M9 9h1M14 9h1M9 13h1M14 13h1',
  clients: 'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75',
  reports: 'M3 3v18h18M7 16v-5M12 16V7M17 16v-8',
  search: 'M11 19a8 8 0 1 0 0-16 8 8 0 0 0 0 16zM21 21l-4.35-4.35',
  dictionaries: 'M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5v15zM4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5',
  users: 'M12 15a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21a8 8 0 0 1 16 0',
};

function NavIcon({ name }: { name: IconName }) {
  return (
    <svg
      className="app-nav__icon"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d={ICON_PATHS[name]} />
    </svg>
  );
}

export function Layout() {
  const { user, logout } = useAuth();
  const { showSuccess } = useToast();
  const navigate = useNavigate();
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [isPasswordModalOpen, setIsPasswordModalOpen] = useState(false);

  if (!user) {
    return null;
  }

  const isAdmin = user.role === 'admin';
  const displayName = user.name?.trim() || user.username;
  const roleLabel = isAdmin ? 'Режим администратора' : 'Режим сотрудника';

  const handleLogout = async () => {
    await logout();
    showSuccess('Вы вышли из системы');
    navigate('/login', { replace: true });
  };

  const closeSidebar = () => setIsSidebarOpen(false);

  return (
    <div className="app-shell">
      {isSidebarOpen && (
        <button
          type="button"
          className="sidebar-overlay"
          onClick={closeSidebar}
          aria-label="Закрыть меню навигации"
        />
      )}
      <aside className={`app-sidebar${isSidebarOpen ? ' app-sidebar--open' : ''}`}>
        <div className="app-sidebar__brand">
          <div className="app-sidebar__logo" aria-hidden="true">Г</div>
          <div>
            <div className="app-sidebar__title">Гостиничная система</div>
            <div className="app-sidebar__subtitle">Управление проживанием</div>
          </div>
        </div>
        <nav className="app-nav" aria-label="Основное меню">
          <div className="app-nav__label">Рабочие разделы</div>
          <NavLink to="/" end className={({ isActive }) => `app-nav__link${isActive ? ' app-nav__link--active' : ''}`} onClick={closeSidebar}>
            <NavIcon name="dashboard" />
            Панель управления
          </NavLink>
          <NavLink to="/bookings" className={({ isActive }) => `app-nav__link${isActive ? ' app-nav__link--active' : ''}`} onClick={closeSidebar}>
            <NavIcon name="bookings" />
            Бронирования
          </NavLink>
          <NavLink to="/rooms" className={({ isActive }) => `app-nav__link${isActive ? ' app-nav__link--active' : ''}`} onClick={closeSidebar}>
            <NavIcon name="rooms" />
            Номера и тарифы
          </NavLink>
          <NavLink to="/stays" className={({ isActive }) => `app-nav__link${isActive ? ' app-nav__link--active' : ''}`} onClick={closeSidebar}>
            <NavIcon name="stays" />
            Заселение и услуги
          </NavLink>
          <NavLink to="/clients" className={({ isActive }) => `app-nav__link${isActive ? ' app-nav__link--active' : ''}`} onClick={closeSidebar}>
            <NavIcon name="clients" />
            Клиенты
          </NavLink>
          <NavLink to="/dictionaries" className={({ isActive }) => `app-nav__link${isActive ? ' app-nav__link--active' : ''}`} onClick={closeSidebar}>
            <NavIcon name="dictionaries" />
            Справочники и тарифы
          </NavLink>
          <NavLink to="/reports" className={({ isActive }) => `app-nav__link${isActive ? ' app-nav__link--active' : ''}`} onClick={closeSidebar}>
            <NavIcon name="reports" />
            Отчёты
          </NavLink>
          <NavLink to="/search" className={({ isActive }) => `app-nav__link${isActive ? ' app-nav__link--active' : ''}`} onClick={closeSidebar}>
            <NavIcon name="search" />
            Поиск
          </NavLink>
          {isAdmin && (
            <>
              <div className="app-nav__label">Администрирование</div>
              <NavLink to="/users" className={({ isActive }) => `app-nav__link${isActive ? ' app-nav__link--active' : ''}`} onClick={closeSidebar}>
                <NavIcon name="users" />
                Пользователи
              </NavLink>
            </>
          )}
        </nav>
      </aside>

      <div className="app-main">
        <header className="app-header">
          <button
            type="button"
            className="app-header__burger"
            onClick={() => setIsSidebarOpen(true)}
            aria-label="Открыть меню навигации"
          >
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
              <path d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>
          <div className="app-user">
            <div className="app-user__info">
              <span className="app-user__name">{displayName}</span>
              <span className="app-user__email">{user.email}</span>
            </div>
            <span className={`role-badge ${isAdmin ? 'role-badge--admin' : 'role-badge--user'}`}>
              {roleLabel}
            </span>
            <button type="button" className="btn btn--secondary" onClick={() => setIsPasswordModalOpen(true)}>
              Сменить пароль
            </button>
            <button type="button" className="btn btn--secondary" onClick={() => void handleLogout()}>
              Выйти
            </button>
          </div>
        </header>
        <main className="app-content">
          <Outlet />
        </main>
      </div>
      <ChangePasswordModal isOpen={isPasswordModalOpen} onClose={() => setIsPasswordModalOpen(false)} />
    </div>
  );
}
