import type { CurrentGuestItem, HotelLoadItem } from '../types/domain';
import { apiClient } from './client';

export async function getCurrentGuests(): Promise<CurrentGuestItem[]> {
  const response = await apiClient.get<CurrentGuestItem[]>('/reports/current-guests');
  return response.data;
}

export async function getHotelLoad(): Promise<HotelLoadItem[]> {
  const response = await apiClient.get<HotelLoadItem[]>('/reports/hotel-load');
  return response.data;
}
