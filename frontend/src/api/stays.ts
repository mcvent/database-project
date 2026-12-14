import type { PaginationParams } from '../types/api';
import type {
  Client,
  ClientPayload,
  Payment,
  PaymentPayload,
  ProvidedService,
  ProvidedServicePayload,
  Stay,
  StayDetails,
  StayPayload,
  StayUpdatePayload,
} from '../types/stay';
import { apiClient } from './client';

export async function getStays(params?: PaginationParams): Promise<Stay[]> {
  const { data } = await apiClient.get<Stay[]>('/stays/', { params });
  return data;
}

export async function getStayDetails(id: number): Promise<StayDetails> {
  const { data } = await apiClient.get<StayDetails>(`/stays/${id}/details`);
  return data;
}

export async function createStay(payload: StayPayload): Promise<Stay> {
  const { data } = await apiClient.post<Stay>('/stays/create', payload);
  return data;
}

export async function updateStay(id: number, payload: StayUpdatePayload): Promise<Stay> {
  const { data } = await apiClient.patch<Stay>(`/stays/${id}`, payload);
  return data;
}

export async function deleteStay(id: number): Promise<void> {
  await apiClient.delete(`/stays/${id}`);
}

export async function createProvidedService(payload: ProvidedServicePayload): Promise<ProvidedService> {
  const { data } = await apiClient.post<ProvidedService>('/provided-services/create', payload);
  return data;
}

export async function updateProvidedService(id: number, payload: Partial<ProvidedServicePayload>): Promise<ProvidedService> {
  const { data } = await apiClient.patch<ProvidedService>(`/provided-services/${id}`, payload);
  return data;
}

export async function deleteProvidedService(id: number): Promise<void> {
  await apiClient.delete(`/provided-services/${id}`);
}

export async function createPayment(payload: PaymentPayload): Promise<Payment> {
  const { data } = await apiClient.post<Payment>('/payments/create', payload);
  return data;
}

export async function getClients(params?: PaginationParams): Promise<Client[]> {
  const { data } = await apiClient.get<Client[]>('/clients/', { params });
  return data;
}

export async function createClient(payload: ClientPayload): Promise<Client> {
  const { data } = await apiClient.post<Client>('/clients/create', payload);
  return data;
}

export async function updateClient(id: number, payload: Partial<ClientPayload>): Promise<Client> {
  const { data } = await apiClient.patch<Client>(`/clients/${id}`, payload);
  return data;
}

export async function deleteClient(id: number): Promise<void> {
  await apiClient.delete(`/clients/${id}`);
}
