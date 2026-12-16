export interface Hotel {
  id?: number;
  name: string;
  address: string | null;
  stars: number | null;
  rating?: string | null;
}

export interface HotelPayload {
  name: string;
  address?: string | null;
  rating?: number | string | null;
  stars?: number | null;
}

export interface DictionaryItem {
  id?: number;
  name: string;
}

export interface PaymentType extends DictionaryItem {
  commision?: string | null;
}

export interface PaymentTypePayload {
  name: string;
  commision?: number | string | null;
}

export interface RoomType {
  id?: number;
  hotel_id?: number;
  name: string;
  description: string | null;
}

export interface RoomTypePayload {
  hotel_id: number;
  name: string;
  description?: string | null;
}

export interface Room {
  id: number;
  room_type_id: number;
  room_number: string;
  floor: number | null;
  capacity: number | null;
  area: string | null;
}

export interface RoomPayload {
  room_type_id: number;
  room_number: string;
  floor?: number | null;
  capacity?: number | null;
  area?: number | string | null;
}

export interface RoomRate {
  id: number;
  room_type_id: number;
  start_date: string;
  end_date: string;
  price_per_night: string;
}

export interface RoomRatePayload {
  room_type_id: number;
  start_date: string;
  end_date: string;
  price_per_night: number | string;
}

export interface RoomTypeDetails {
  id: number;
  hotel_id: number;
  name: string;
  description: string | null;
  rooms: Room[];
  room_rates: RoomRate[];
}

export interface Service {
  id?: number;
  name: string;
  unit: string | null;
}

export interface ServicePayload {
  name: string;
  unit?: string | null;
}

export interface ServiceRate {
  id?: number;
  service_id?: number;
  service_name?: string;
  start_date: string;
  end_date: string;
  price: string;
}

export interface ServiceRatePayload {
  service_id: number;
  start_date: string;
  end_date: string;
  price: number | string;
}

export interface ActualServicePrice {
  service_name: string;
  unit_of_measure: string | null;
  current_price: string;
}

export interface SelectOption {
  value: number | string;
  label: string;
  disabled?: boolean;
}
