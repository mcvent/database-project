import type { PaginationParams } from '../types/api';
import type { Room, RoomPayload, RoomTypeDetails } from '../types/dictionary';
import { apiClient } from './client';

export async function getRooms(params?: PaginationParams): Promise<Room[]> {
  const { data } = await apiClient.get<Room[]>('/rooms/', { params });
  return data;
}

export async function getRoomTypeDetails(id: number): Promise<RoomTypeDetails> {
  const { data } = await apiClient.get<RoomTypeDetails>(`/room-types/${id}/details`);
  return data;
}

export async function createRoom(payload: RoomPayload): Promise<Room> {
  const { data } = await apiClient.post<Room>('/rooms/create', payload);
  return data;
}

export async function updateRoom(id: number, payload: Partial<RoomPayload>): Promise<Room> {
  const { data } = await apiClient.patch<Room>(`/rooms/${id}`, payload);
  return data;
}

export async function deleteRoom(id: number): Promise<void> {
  await apiClient.delete(`/rooms/${id}`);
}
