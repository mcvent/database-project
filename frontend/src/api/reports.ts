import type { PaginationParams } from '../types/api';
import type {
  AccrueBonusesResponse,
  AvailableRoomItem,
  ClientCategoryResponse,
  CurrentGuestItem,
  HotelLoadItem,
  ReportMessageResponse,
  StayCostResponse,
  StayInvoiceItem,
} from '../types/report';
import { apiClient } from './client';

export async function getCurrentGuests(params?: PaginationParams): Promise<CurrentGuestItem[]> {
  const { data } = await apiClient.get<CurrentGuestItem[]>('/reports/current-guests', { params });
  return data;
}

export async function getHotelLoad(params?: PaginationParams): Promise<HotelLoadItem[]> {
  const { data } = await apiClient.get<HotelLoadItem[]>('/reports/hotel-load', { params });
  return data;
}

export async function refreshHotelLoad(): Promise<ReportMessageResponse> {
  const { data } = await apiClient.post<ReportMessageResponse>('/reports/hotel-load/refresh');
  return data;
}

export async function getStayCost(stayId: number): Promise<StayCostResponse> {
  const { data } = await apiClient.get<StayCostResponse>(`/reports/stay-cost/${stayId}`);
  return data;
}

export async function getStayInvoice(stayId: number): Promise<StayInvoiceItem[]> {
  const { data } = await apiClient.get<StayInvoiceItem[]>(`/reports/stay-invoice/${stayId}`);
  return data;
}

export async function getClientCategory(clientId: number, vipThreshold = 5, goldThreshold = 3): Promise<ClientCategoryResponse> {
  const { data } = await apiClient.get<ClientCategoryResponse>(`/reports/client-category/${clientId}`, {
    params: { vip_threshold: vipThreshold, gold_threshold: goldThreshold },
  });
  return data;
}

export async function getAvailableRooms(hotelId: number, checkIn: string, checkOut: string): Promise<AvailableRoomItem[]> {
  const { data } = await apiClient.get<AvailableRoomItem[]>('/reports/available-rooms', {
    params: { hotel_id: hotelId, check_in: checkIn, check_out: checkOut },
  });
  return data;
}

export async function accrueBonuses(percent: number): Promise<AccrueBonusesResponse> {
  const { data } = await apiClient.post<AccrueBonusesResponse>('/reports/accrue-bonuses', { percent });
  return data;
}
