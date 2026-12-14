import axios from 'axios';
import type { ApiErrorBody } from '../types/api';

const TECHNICAL_TRANSLATIONS: Record<string, string> = {
  'Not Found': 'Запрошенный ресурс не найден',
  'Unauthorized': 'Требуется авторизация. Войдите в систему',
  'Forbidden': 'Недостаточно прав для выполнения операции',
  'Internal Server Error': 'Внутренняя ошибка сервера',
  'Bad Request': 'Некорректный запрос',
  'Unprocessable Entity': 'Некорректные данные формы',
};

export function extractErrorMessage(error: unknown): string {
  if (axios.isAxiosError<ApiErrorBody>(error)) {
    const responseData = error.response?.data;

    if (typeof responseData?.detail === 'string' && responseData.detail.trim().length > 0) {
      return TECHNICAL_TRANSLATIONS[responseData.detail] ?? responseData.detail;
    }

    if (Array.isArray(responseData?.detail) && responseData.detail.length > 0) {
      return responseData.detail
        .map((item) => item.msg.replace(/^Value error,\s*/i, ''))
        .join('; ');
    }

    if (error.code === 'ECONNABORTED') {
      return 'Превышено время ожидания ответа сервера. Попробуйте повторить запрос';
    }

    if (!error.response) {
      return 'Не удалось связаться с сервером. Проверьте, что сервис запущен, и повторите попытку';
    }

    if (error.response.status === 401) {
      return 'Неверный логин или пароль';
    }

    if (error.response.status === 403) {
      return 'Недостаточно прав для выполнения операции';
    }
  }

  return 'Произошла непредвиденная ошибка. Попробуйте повторить попытку позже';
}
