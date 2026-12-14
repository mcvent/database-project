import type { UserRole } from '../types/auth';
import type { Client, Room, Stay } from '../types/domain';
import { getClients, getStays } from './stays';
import { getDictionaryList, getHotels, getPaymentTypes, getRoomTypes, getServices } from './dictionaries';
import { getRooms } from './rooms';
import { searchBookings } from './search';

export interface ReferenceData {
  hotels: Array<{ id: number; name: string; stars: number | null }>;
  roomTypes: Array<{ id: number; hotel_id?: number; name: string; description: string | null }>;
  statuses: Array<{ id: number; name: string }>;
  services: Array<{ id: number; name: string; unit: string | null }>;
  paymentTypes: Array<{ id: number; name: string }>;
  clients: Client[];
  rooms: Room[];
  stays: Stay[];
  hotelName: (id?: number | null) => string;
  roomTypeName: (id?: number | null) => string;
  statusName: (id?: number | null) => string;
  serviceName: (id?: number | null) => string;
  paymentTypeName: (id?: number | null) => string;
  clientName: (id?: number | null) => string;
  roomLabel: (id?: number | null) => string;
  stayLabel: (id?: number | null) => string;
}

export async function loadReferenceData(role: UserRole): Promise<ReferenceData> {
  const [hotelsRaw, roomTypesRaw, statusesRaw, servicesRaw, paymentTypesRaw, clients, rooms, stays] = await Promise.all([
    getHotels({ limit: 500 }),
    getRoomTypes({ limit: 500 }),
    getDictionaryList('booking-statuses', { limit: 500 }),
    getServices({ limit: 500 }),
    getPaymentTypes({ limit: 500 }),
    getClients({ limit: 500 }),
    getRooms({ limit: 1000 }),
    getStays({ limit: 500 }),
  ]);

  let hotels = hotelsRaw
    .filter((item): item is typeof item & { id: number } => typeof item.id === 'number')
    .map((item) => ({ id: item.id, name: item.name, stars: item.stars }));
  let roomTypes = roomTypesRaw
    .filter((item): item is typeof item & { id: number } => typeof item.id === 'number')
    .map((item) => ({ id: item.id, hotel_id: item.hotel_id, name: item.name, description: item.description }));
  let statuses = statusesRaw
    .filter((item): item is typeof item & { id: number } => typeof item.id === 'number')
    .map((item) => ({ id: item.id, name: item.name }));

  if (role === 'user') {
    const searchItems = await searchBookings({ limit: 1000 });
    const hotelMap = new Map<number, string>();
    const roomTypeMap = new Map<number, { hotel_id: number; name: string }>();
    const statusMap = new Map<number, string>();
    for (const item of searchItems) {
      hotelMap.set(item.hotel_id, item.hotel_name);
      roomTypeMap.set(item.room_type_id, { hotel_id: item.hotel_id, name: item.room_type_name });
      statusMap.set(item.status_id, item.status_name);
    }
    hotels = Array.from(hotelMap.entries()).map(([id, name]) => ({
      id,
      name,
      stars: hotelsRaw.find((hotel) => hotel.name === name)?.stars ?? null,
    }));
    roomTypes = Array.from(roomTypeMap.entries()).map(([id, info]) => ({
      id,
      hotel_id: info.hotel_id,
      name: info.name,
      description: roomTypesRaw.find((type) => type.name === info.name)?.description ?? null,
    }));
    statuses = Array.from(statusMap.entries()).map(([id, name]) => ({ id, name }));
  }

  const services = servicesRaw
    .filter((item): item is typeof item & { id: number } => typeof item.id === 'number')
    .map((item) => ({ id: item.id, name: item.name, unit: item.unit }));
  const paymentTypes = paymentTypesRaw
    .filter((item): item is typeof item & { id: number } => typeof item.id === 'number')
    .map((item) => ({ id: item.id, name: item.name }));

  const findName = <T extends { id: number; name: string }>(list: T[], id?: number | null) =>
    id == null ? '—' : (list.find((item) => item.id === id)?.name ?? `Запись № ${id}`);

  const clientName = (id?: number | null) =>
    id == null ? '—' : (clients.find((client) => client.id === id)?.full_name ?? `Клиент № ${id}`);

  const roomLabel = (id?: number | null) => {
    if (id == null) return '—';
    const room = rooms.find((item) => item.id === id);
    return room ? `№ ${room.room_number} (вместимость: ${room.capacity ?? '—'})` : `Номер № ${id}`;
  };

  const stayLabel = (id?: number | null) => {
    if (id == null) return '—';
    const stay = stays.find((item) => item.id === id);
    if (!stay) return `Проживание № ${id}`;
    const room = rooms.find((item) => item.id === stay.room_id);
    return `№ ${id} · ${clientName(stay.client_id)} · комн. ${room?.room_number ?? stay.room_id} · заезд ${stay.actual_check_in.split('-').reverse().join('.')}`;
  };

  return {
    hotels,
    roomTypes,
    statuses,
    services,
    paymentTypes,
    clients,
    rooms,
    stays,
    hotelName: (id) => findName(hotels, id),
    roomTypeName: (id) => findName(roomTypes, id),
    statusName: (id) => findName(statuses, id),
    serviceName: (id) => findName(services, id),
    paymentTypeName: (id) => findName(paymentTypes, id),
    clientName,
    roomLabel,
    stayLabel,
  };
}
