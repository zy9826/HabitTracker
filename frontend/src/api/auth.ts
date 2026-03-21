import { http } from './http';

export interface AuthUser {
  id: number;
  username: string;
  email: string | null;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: AuthUser;
}

export async function login(username: string, password: string) {
  const { data } = await http.post<TokenResponse>('/auth/login', { username, password });
  return data;
}

export async function register(username: string, password: string, email?: string) {
  const { data } = await http.post<TokenResponse>('/auth/register', {
    username,
    password,
    email: email || undefined,
  });
  return data;
}

export async function fetchCurrentUser() {
  const { data } = await http.get<AuthUser>('/users/me');
  return data;
}
