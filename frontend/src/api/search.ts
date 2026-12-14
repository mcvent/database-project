import type { BookingSearchFilters, BookingSearchItem, ReviewSearchItem } from '../types/search';
import { apiClient } from './client';

function compactParams<T extends object>(filters: T): Partial<T> {
  return Object.fromEntries(
    Object.entries(filters).filter(([, value]) => value !== undefined && value !== null && value !== ''),
  ) as Partial<T>;
}

export async function searchBookings(filters: BookingSearchFilters): Promise<BookingSearchItem[]> {
  const { data } = await apiClient.get<BookingSearchItem[]>('/search/', { params: compactParams(filters) });
  return data;
}

export async function searchReviews(query: string): Promise<ReviewSearchItem[]> {
  const { data } = await apiClient.get<ReviewSearchItem[]>('/search/reviews', { params: { query } });
  return data;
}
