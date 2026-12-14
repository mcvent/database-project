import { Navigate, Outlet } from 'react-router-dom';
import { useAuth } from '../context/auth-context';
import { useToast } from '../context/toast-context';
import { useEffect } from 'react';

export function AdminRoute() {
  const { user } = useAuth();
  const { showInfo } = useToast();

  const isAdmin = user?.role === 'admin';

  useEffect(() => {
    if (!isAdmin) {
      showInfo('Доступ ограничен', 'Этот раздел доступен только в режиме администратора');
    }
  }, [isAdmin, showInfo]);

  if (!isAdmin) {
    return <Navigate to="/" replace />;
  }

  return <Outlet />;
}
