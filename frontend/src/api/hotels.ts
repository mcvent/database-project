import type { Hotel } from '../types/domain';
import type { PaginationParams } from '../types/api';
import { apiClient } from './client';

export async function getHotels(params?: PaginationParams): Promise<Hotel[]> {
  const response = await apiClient.get<Hotel[]>('/hotels/', { params });
  return response.data;
}
