import axios, { AxiosError } from 'axios';
import type { InternalAxiosRequestConfig } from 'axios';
import type { TokenResponse } from '../types/auth';
import { tokenStorage } from './tokenStorage';

export const API_BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8001/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

interface RetryableConfig extends InternalAxiosRequestConfig {
  _isRetry?: boolean;
}

const AUTH_FREE_ROUTES = ['/auth/login', '/auth/refresh', '/auth/logout'];

let refreshPromise: Promise<TokenResponse> | null = null;

async function performRefresh(refreshToken: string): Promise<TokenResponse> {
  const { data } = await axios.post<TokenResponse>(
    `${API_BASE_URL}/auth/refresh`,
    { refresh_token: refreshToken },
    { headers: { 'Content-Type': 'application/json' } },
  );
  tokenStorage.save(data);
  return data;
}

apiClient.interceptors.request.use((config) => {
  const isAuthFree = AUTH_FREE_ROUTES.some((route) => config.url?.startsWith(route));
  if (!isAuthFree) {
    const token = tokenStorage.getAccessToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as RetryableConfig | undefined;
    const isAuthFree = AUTH_FREE_ROUTES.some((route) => originalRequest?.url?.startsWith(route));

    if (
      error.response?.status !== 401 ||
      !originalRequest ||
      originalRequest._isRetry ||
      isAuthFree
    ) {
      return Promise.reject(error);
    }

    const refreshToken = tokenStorage.getRefreshToken();
    if (!refreshToken) {
      tokenStorage.clear();
      window.dispatchEvent(new Event('auth:session-expired'));
      return Promise.reject(error);
    }

    originalRequest._isRetry = true;

    try {
      refreshPromise ??= performRefresh(refreshToken).finally(() => {
        refreshPromise = null;
      });
      const tokens = await refreshPromise;
      originalRequest.headers.Authorization = `Bearer ${tokens.access_token}`;
      return await apiClient(originalRequest);
    } catch (refreshError) {
      tokenStorage.clear();
      window.dispatchEvent(new Event('auth:session-expired'));
      return Promise.reject(refreshError);
    }
  },
);
