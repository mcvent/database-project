export type UserRole = 'admin' | 'user';

export interface UserResponse {
  id: string;
  email: string;
  username: string;
  role: UserRole;
  name: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface LoginRequest {
  email_or_username: string;
  password: string;
}

export interface RefreshRequest {
  refresh_token: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
}

export interface UserUpdateRequest {
  name?: string | null;
}

export interface ChangePasswordRequest {
  old_password: string;
  new_password: string;
}

export interface UserCreateRequest {
  email: string;
  username: string;
  password: string;
  role: UserRole;
  name?: string | null;
}

export interface UserAccessUpdateRequest {
  role?: UserRole;
  is_active?: boolean;
}
