import type { PaginationParams } from '../types/api';
import type {
  ActualServicePrice,
  DictionaryItem,
  Hotel,
  HotelPayload,
  PaymentType,
  PaymentTypePayload,
  RoomRate,
  RoomRatePayload,
  RoomType,
  RoomTypePayload,
  Service,
  ServicePayload,
  ServiceRate,
  ServiceRatePayload,
} from '../types/dictionary';
import { apiClient } from './client';

export async function getHotels(params?: PaginationParams): Promise<Hotel[]> {
  const { data } = await apiClient.get<Hotel[]>('/hotels/', { params });
  return data;
}

export async function createHotel(payload: HotelPayload): Promise<Hotel> {
  const { data } = await apiClient.post<Hotel>('/hotels/create', payload);
  return data;
}

export async function updateHotel(id: number, payload: Partial<HotelPayload>): Promise<Hotel> {
  const { data } = await apiClient.patch<Hotel>(`/hotels/${id}`, payload);
  return data;
}

export async function deleteHotel(id: number): Promise<void> {
  await apiClient.delete(`/hotels/${id}`);
}

export async function getDictionaryList(endpoint: 'booking-statuses' | 'positions', params?: PaginationParams): Promise<DictionaryItem[]> {
  const { data } = await apiClient.get<DictionaryItem[]>(`/${endpoint}/`, { params });
  return data;
}

export async function createDictionaryItem(endpoint: 'booking-statuses' | 'positions', name: string): Promise<DictionaryItem> {
  const { data } = await apiClient.post<DictionaryItem>(`/${endpoint}/create`, { name });
  return data;
}

export async function updateDictionaryItem(endpoint: 'booking-statuses' | 'positions', id: number, name: string): Promise<DictionaryItem> {
  const { data } = await apiClient.patch<DictionaryItem>(`/${endpoint}/${id}`, { name });
  return data;
}

export async function deleteDictionaryItem(endpoint: 'booking-statuses' | 'positions', id: number): Promise<void> {
  await apiClient.delete(`/${endpoint}/${id}`);
}

export async function getPaymentTypes(params?: PaginationParams): Promise<PaymentType[]> {
  const { data } = await apiClient.get<PaymentType[]>('/payment-types/', { params });
  return data;
}

export async function createPaymentType(payload: PaymentTypePayload): Promise<PaymentType> {
  const { data } = await apiClient.post<PaymentType>('/payment-types/create', payload);
  return data;
}

export async function updatePaymentType(id: number, payload: Partial<PaymentTypePayload>): Promise<PaymentType> {
  const { data } = await apiClient.patch<PaymentType>(`/payment-types/${id}`, payload);
  return data;
}

export async function deletePaymentType(id: number): Promise<void> {
  await apiClient.delete(`/payment-types/${id}`);
}

export async function getRoomTypes(params?: PaginationParams): Promise<RoomType[]> {
  const { data } = await apiClient.get<RoomType[]>('/room-types/', { params });
  return data;
}

export async function createRoomType(payload: RoomTypePayload): Promise<RoomType> {
  const { data } = await apiClient.post<RoomType>('/room-types/create', payload);
  return data;
}

export async function updateRoomType(id: number, payload: Partial<RoomTypePayload>): Promise<RoomType> {
  const { data } = await apiClient.patch<RoomType>(`/room-types/${id}`, payload);
  return data;
}

export async function deleteRoomType(id: number): Promise<void> {
  await apiClient.delete(`/room-types/${id}`);
}

export async function createRoomRate(payload: RoomRatePayload): Promise<RoomRate> {
  const { data } = await apiClient.post<RoomRate>('/room-types/rates/create', payload);
  return data;
}

export async function updateRoomRate(id: number, payload: Partial<RoomRatePayload>): Promise<RoomRate> {
  const { data } = await apiClient.patch<RoomRate>(`/room-types/rates/${id}`, payload);
  return data;
}

export async function deleteRoomRate(id: number): Promise<void> {
  await apiClient.delete(`/room-types/rates/${id}`);
}

export async function getServices(params?: PaginationParams): Promise<Service[]> {
  const { data } = await apiClient.get<Service[]>('/services/', { params });
  return data;
}

export async function createService(payload: ServicePayload): Promise<Service> {
  const { data } = await apiClient.post<Service>('/services/create', payload);
  return data;
}

export async function updateService(id: number, payload: Partial<ServicePayload>): Promise<Service> {
  const { data } = await apiClient.patch<Service>(`/services/${id}`, payload);
  return data;
}

export async function deleteService(id: number): Promise<void> {
  await apiClient.delete(`/services/${id}`);
}

export async function getServicesPricelist(params?: PaginationParams): Promise<ActualServicePrice[]> {
  const { data } = await apiClient.get<ActualServicePrice[]>('/services/pricelist', { params });
  return data;
}

export async function getServiceRates(params?: PaginationParams): Promise<ServiceRate[]> {
  const { data } = await apiClient.get<ServiceRate[]>('/services/rates', { params });
  return data;
}

export async function createServiceRate(payload: ServiceRatePayload): Promise<ServiceRate> {
  const { data } = await apiClient.post<ServiceRate>('/services/rates/create', payload);
  return data;
}

export async function updateServiceRate(id: number, payload: Partial<ServiceRatePayload>): Promise<ServiceRate> {
  const { data } = await apiClient.patch<ServiceRate>(`/services/rates/${id}`, payload);
  return data;
}

export async function deleteServiceRate(id: number): Promise<void> {
  await apiClient.delete(`/services/rates/${id}`);
}
