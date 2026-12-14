export interface StayCostResponse {
  stay_id: number;
  total_cost: string;
}

export interface StayInvoiceItem {
  service_name: string;
  quantity: number;
  price: string;
  total: string;
}

export interface ClientCategoryResponse {
  client_id: number;
  category: 'VIP' | 'Gold' | 'Standard' | string;
}

export interface AvailableRoomItem {
  room_id: number;
  room_number: string;
  room_type_name: string;
  capacity: number;
  price_per_night: string;
}

export interface CurrentGuestItem {
  hotel_name: string;
  room_number: string;
  client_name: string;
  client_phone: string | null;
  actual_check_in: string;
  actual_check_out: string | null;
}

export interface HotelLoadItem {
  hotel_name: string;
  room_type_name: string;
  total_stays: number;
  avg_days: string | null;
  total_days: number | null;
}

export interface AccrueBonusesResponse {
  percent: string;
  total_accrued_points: number;
}

export interface ReportMessageResponse {
  message: string;
}
