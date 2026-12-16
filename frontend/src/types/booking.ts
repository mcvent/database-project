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

export interface BookingListFilters {
  client_id?: number;
  status_id?: number;
  skip?: number;
  limit?: number;
}

export interface NewBookingViewPayload {
  client_passport: string;
  room_type_id: number;
  status_id?: number;
  employee_id?: number | null;
  check_in_date: string;
  check_out_date: string;
  guests_count: number;
  prepayment?: number | string;
}

export interface TwoGuestsBookingViewPayload {
  client_id: number;
  room_type_id: number;
  status_id?: number;
  employee_id?: number | null;
  check_in_date: string;
  check_out_date: string;
  guests_count?: number;
  prepayment?: number | string;
}

export interface ActiveBookingViewPayload {
  status_id?: number | null;
  guests_count?: number | null;
}
