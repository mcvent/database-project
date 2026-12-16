import type { PaginationParams } from '../types/api';
import type { UserAccessUpdateRequest, UserCreateRequest, UserResponse } from '../types/auth';
import { apiClient } from './client';

export async function getUsers(params?: PaginationParams): Promise<UserResponse[]> {
  const { data } = await apiClient.get<UserResponse[]>('/users/', { params });
  return data;
}

export async function createUser(payload: UserCreateRequest): Promise<UserResponse> {
  const { data } = await apiClient.post<UserResponse>('/users/', payload);
  return data;
}

export async function updateUserAccess(id: string, payload: UserAccessUpdateRequest): Promise<UserResponse> {
  const { data } = await apiClient.patch<UserResponse>(`/users/${id}/access`, payload);
  return data;
}

export async function deleteUser(id: string): Promise<void> {
  await apiClient.delete(`/users/${id}`);
}
