import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { AdminRoute } from './components/AdminRoute';
import { Layout } from './components/Layout';
import { ProtectedRoute } from './components/ProtectedRoute';
import { AuthProvider } from './context/AuthProvider';
import { ToastProvider } from './context/ToastProvider';
import { BookingsPage } from './pages/BookingsPage';
import { ClientsPage } from './pages/ClientsPage';
import { DashboardPage } from './pages/DashboardPage';
import { DictionariesPage } from './pages/DictionariesPage';
import { LoginPage } from './pages/LoginPage';
import { NotFoundPage } from './pages/NotFoundPage';
import { ReportsPage } from './pages/ReportsPage';
import { RoomsAndStaysPage } from './pages/RoomsAndStaysPage';
import { SearchPage } from './pages/SearchPage';
import { UsersPage } from './pages/UsersPage';

export default function App() {
  return (
    <ToastProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route element={<ProtectedRoute />}>
              <Route element={<Layout />}>
                <Route path="/" element={<DashboardPage />} />
                <Route path="/bookings" element={<BookingsPage />} />
                <Route path="/rooms" element={<RoomsAndStaysPage mode="rooms" />} />
                <Route path="/stays" element={<RoomsAndStaysPage mode="stays" />} />
                <Route path="/clients" element={<ClientsPage />} />
                <Route path="/reports" element={<ReportsPage />} />
                <Route path="/search" element={<SearchPage />} />
                <Route path="/dictionaries" element={<DictionariesPage />} />
                <Route element={<AdminRoute />}>
                  <Route path="/users" element={<UsersPage />} />
                </Route>
              </Route>
            </Route>
            <Route path="*" element={<NotFoundPage />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ToastProvider>
  );
}
