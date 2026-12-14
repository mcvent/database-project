import type {
  ChangePasswordRequest,
  LoginRequest,
  TokenResponse,
  UserResponse,
  UserUpdateRequest,
} from '../types/auth';
import { apiClient } from './client';

export async function login(data: LoginRequest): Promise<TokenResponse> {
  const response = await apiClient.post<TokenResponse>('/auth/login', data);
  return response.data;
}

export async function logout(refreshToken: string): Promise<void> {
  await apiClient.post('/auth/logout', { refresh_token: refreshToken });
}

export async function getCurrentUser(): Promise<UserResponse> {
  const response = await apiClient.get<UserResponse>('/users/me');
  return response.data;
}

export async function updateCurrentUser(data: UserUpdateRequest): Promise<UserResponse> {
  const response = await apiClient.patch<UserResponse>('/users/me', data);
  return response.data;
}

export async function changePassword(data: ChangePasswordRequest): Promise<UserResponse> {
  const response = await apiClient.post<UserResponse>('/users/me/password', data);
  return response.data;
}
