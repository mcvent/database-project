export interface BookingSearchItem {
  booking_id: number;
  client_id: number;
  client_name: string;
  client_phone: string | null;
  hotel_id: number;
  hotel_name: string;
  room_type_id: number;
  room_type_name: string;
  status_id: number;
  status_name: string;
  stay_id: number | null;
  room_id: number | null;
  room_number: string | null;
  check_in_date: string | null;
  check_out_date: string | null;
  actual_check_in: string | null;
  actual_check_out: string | null;
  total_paid: string;
}

export interface ReviewSearchItem {
  id: number;
  stay_id: number;
  client_id: number;
  client_name: string;
  rating: number | null;
  text: string | null;
  date: string | null;
}

export interface BookingSearchFilters {
  client_name?: string;
  hotel_name?: string;
  status_name?: string;
  check_in_from?: string;
  check_out_to?: string;
  room_number?: string;
  min_payment_amount?: number;
  skip?: number;
  limit?: number;
}
