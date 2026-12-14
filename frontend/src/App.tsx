import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { AdminRoute } from './components/AdminRoute';
import { Layout } from './components/Layout';
import { ProtectedRoute } from './components/ProtectedRoute';
import { AuthProvider } from './context/AuthProvider';
import { ToastProvider } from './context/ToastProvider';
import { DashboardPage } from './pages/DashboardPage';
import { LoginPage } from './pages/LoginPage';
import { NotFoundPage } from './pages/NotFoundPage';
import { SectionPlaceholderPage } from './pages/SectionPlaceholderPage';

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
                <Route
                  path="/bookings"
                  element={
                    <SectionPlaceholderPage
                      title="Бронирования"
                      description="Создание, изменение и отмена бронирований гостей."
                      plannedFeatures={[
                        'Форма ввода через представление с поиском клиента по паспорту',
                        'Оформление брони на двух гостей с проверкой условий базы данных',
                        'Изменение статуса и количества гостей, отмена с автоматическим возвратом предоплаты',
                      ]}
                    />
                  }
                />
                <Route
                  path="/stays"
                  element={
                    <SectionPlaceholderPage
                      title="Проживания"
                      description="Заселение и выселение гостей, оказанные услуги и платежи."
                      plannedFeatures={[
                        'Мастер-детальная карточка проживания с услугами и платежами',
                        'Контроль вместимости номера и дат проживания на стороне базы данных',
                        'Расчёт полной стоимости проживания и детализация счёта',
                      ]}
                    />
                  }
                />
                <Route
                  path="/rooms"
                  element={
                    <SectionPlaceholderPage
                      title="Номера и типы"
                      description="Справочник номерного фонда и связанных тарифов."
                      plannedFeatures={[
                        'Мастер-детальная форма «Тип номера → Номера и тарифы»',
                        'Просмотр сведений с учётом режима администратора или сотрудника',
                        'Подбор свободных номеров на выбранные даты заезда и выезда',
                      ]}
                    />
                  }
                />
                <Route
                  path="/clients"
                  element={
                    <SectionPlaceholderPage
                      title="Клиенты"
                      description="База гостей гостиничного комплекса."
                      plannedFeatures={[
                        'Поиск и просмотр карточек клиентов',
                        'Добавление и редактирование контактных данных',
                        'Определение категории лояльности гостя',
                      ]}
                    />
                  }
                />
                <Route
                  path="/reports"
                  element={
                    <SectionPlaceholderPage
                      title="Отчёты"
                      description="Экранные отчёты на основе хранимых функций и представлений базы данных."
                      plannedFeatures={[
                        'Стоимость проживания и счёт за дополнительные услуги',
                        'Свободные номера на даты и загрузка гостиниц',
                        'Список текущих гостей и начисление бонусных баллов (для администратора)',
                      ]}
                    />
                  }
                />
                <Route element={<AdminRoute />}>
                  <Route
                    path="/dictionaries"
                    element={
                      <SectionPlaceholderPage
                        title="Справочники и тарифы"
                        description="Ведение нормативно-справочной информации гостиничной системы."
                        plannedFeatures={[
                          'Формы ввода гостиниц, статусов бронирований, способов оплаты и должностей',
                          'Управление типами номеров, услугами и периодами действия тарифов',
                          'Просмотр актуального прейскуранта услуг',
                        ]}
                      />
                    }
                  />
                  <Route
                    path="/users"
                    element={
                      <SectionPlaceholderPage
                        title="Пользователи"
                        description="Управление учётными записями сотрудников (только для администратора)."
                        plannedFeatures={[
                          'Создание учётных записей с ролями администратора или сотрудника',
                          'Изменение роли и блокировка учётных записей',
                          'Смена паролей с проверкой сложности',
                        ]}
                      />
                    }
                  />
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
