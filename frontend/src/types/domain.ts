export interface Hotel {
  id?: number;
  name: string;
  address: string | null;
  stars: number | null;
  rating?: string | null;
}

export interface RoomType {
  id?: number;
  hotel_id?: number;
  name: string;
  description: string | null;
}

export interface DictionaryItem {
  id?: number;
  name: string;
}

export interface Room {
  id: number;
  room_type_id: number;
  room_number: string;
  floor: number | null;
  capacity: number | null;
  area: string | null;
}

export interface Client {
  id: number;
  full_name: string;
  phone: string | null;
  passport: string | null;
  email: string | null;
  birth_date: string | null;
}

export interface Booking {
  id: number;
  client_id: number;
  room_type_id: number;
  status_id: number;
  employee_id: number | null;
  booking_date: string | null;
  check_in_date: string | null;
  check_out_date: string | null;
  guests_count: number | null;
  prepayment: string | null;
}

export interface Stay {
  id: number;
  client_id: number;
  room_id: number;
  booking_id: number | null;
  actual_check_in: string;
  actual_check_out: string | null;
  days_count: number | null;
  guests_count: number | null;
}

export interface CurrentGuestItem {
  hotel_name: string;
  room_number: string;
  client_name: string;
  client_phone: string | null;
  actual_check_in: string;
  actual_check_out: string | null;
}

export interface AvailableRoomItem {
  room_id: number;
  room_number: string;
  room_type_name: string;
  capacity: number;
  price_per_night: string;
}

export interface HotelLoadItem {
  hotel_name: string;
  room_type_name: string;
  total_stays: number;
  avg_days: string | null;
  total_days: number | null;
}
