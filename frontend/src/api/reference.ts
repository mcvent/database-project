import type { Client, Room, Stay } from '../types/domain';
import { getClients, getStays } from './stays';
import { getDictionaryList, getHotels, getPaymentTypes, getRoomTypes, getServices } from './dictionaries';
import { getRooms } from './rooms';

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
  roomHotelId: (room: Room) => number | undefined;
  stayLabel: (id?: number | null) => string;
}

export async function loadReferenceData(): Promise<ReferenceData> {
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

  const hotels = hotelsRaw
    .filter((item): item is typeof item & { id: number } => typeof item.id === 'number')
    .map((item) => ({ id: item.id, name: item.name, stars: item.stars }));
  const roomTypes = roomTypesRaw
    .filter((item): item is typeof item & { id: number } => typeof item.id === 'number')
    .map((item) => ({ id: item.id, hotel_id: item.hotel_id, name: item.name, description: item.description }));
  const statuses = statusesRaw
    .filter((item): item is typeof item & { id: number } => typeof item.id === 'number')
    .map((item) => ({ id: item.id, name: item.name }));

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

  const roomHotelId = (room: Room) =>
    roomTypes.find((type) => type.id === room.room_type_id)?.hotel_id;

  const roomLabel = (id?: number | null) => {
    if (id == null) return '—';
    const room = rooms.find((item) => item.id === id);
    if (!room) return `Номер № ${id}`;
    const hotel = hotels.find((item) => item.id === roomHotelId(room));
    const prefix = hotel ? `${hotel.name}, ` : '';
    return `${prefix}№ ${room.room_number} (вместимость: ${room.capacity ?? '—'})`;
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
    roomHotelId,
    stayLabel,
  };
}
