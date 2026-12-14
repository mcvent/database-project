import type { PaymentType } from './dictionary';

export interface Client {
  id: number;
  full_name: string;
  phone: string | null;
  passport: string | null;
  email: string | null;
  birth_date: string | null;
}

export interface ClientPayload {
  full_name: string;
  phone?: string | null;
  passport?: string | null;
  email?: string | null;
  birth_date?: string | null;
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

export interface StayPayload {
  client_id: number;
  room_id: number;
  booking_id?: number | null;
  actual_check_in: string;
  actual_check_out?: string | null;
  days_count?: number | null;
  guests_count?: number | null;
}

export interface StayUpdatePayload {
  actual_check_in?: string;
  actual_check_out?: string | null;
  days_count?: number | null;
  guests_count?: number | null;
}

export interface ProvidedService {
  id: number;
  stay_id: number;
  service_id: number;
  quantity: number;
  date: string | null;
}

export interface ProvidedServicePayload {
  stay_id: number;
  service_id: number;
  quantity: number;
  date?: string | null;
}

export interface Payment {
  id: number;
  stay_id: number | null;
  booking_id: number | null;
  payment_type_id: number;
  amount: string;
  date: string | null;
}

export interface PaymentPayload {
  stay_id?: number | null;
  booking_id?: number | null;
  payment_type_id: number;
  amount: number | string;
  date?: string | null;
}

export interface StayDetails {
  id: number;
  client_id: number;
  room_id: number;
  booking_id: number | null;
  actual_check_in: string;
  actual_check_out: string | null;
  days_count: number | null;
  guests_count: number | null;
  provided_services: ProvidedService[];
  payments: Payment[];
}

export type PaymentTypeOption = Pick<PaymentType, 'id' | 'name'>;
