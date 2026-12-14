import type {
  ActiveBookingViewPayload,
  Booking,
  BookingListFilters,
  NewBookingViewPayload,
  TwoGuestsBookingViewPayload,
} from '../types/booking';
import { apiClient } from './client';

export async function getBookings(params?: BookingListFilters): Promise<Booking[]> {
  const { data } = await apiClient.get<Booking[]>('/bookings/', { params });
  return data;
}

export async function createBookingViaView(payload: NewBookingViewPayload): Promise<Booking> {
  const { data } = await apiClient.post<Booking>('/bookings/create-via-view', payload);
  return data;
}

export async function createTwoGuestsViaView(payload: TwoGuestsBookingViewPayload): Promise<Booking> {
  const { data } = await apiClient.post<Booking>('/bookings/two-guests-via-view', payload);
  return data;
}

export async function updateBookingViaView(id: number, payload: ActiveBookingViewPayload): Promise<Booking> {
  const { data } = await apiClient.patch<Booking>(`/bookings/${id}/via-view`, payload);
  return data;
}

export async function cancelBookingViaView(id: number): Promise<void> {
  await apiClient.delete(`/bookings/${id}/via-view`);
}
