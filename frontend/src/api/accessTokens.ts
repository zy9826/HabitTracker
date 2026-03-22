import { http } from './http';

export interface PersonalAccessTokenItem {
  id: number;
  name: string;
  token_prefix: string;
  can_access_private_items: boolean;
  note: string | null;
  last_used_at: string | null;
  revoked_at: string | null;
  created_at: string;
}

export interface PersonalAccessTokenCreateResponse {
  id: number;
  name: string;
  token: string;
  token_prefix: string;
  can_access_private_items: boolean;
  note: string | null;
  created_at: string;
}

interface PersonalAccessTokenListResponse {
  items: PersonalAccessTokenItem[];
  total: number;
}

export async function fetchAccessTokens() {
  const { data } = await http.get<PersonalAccessTokenListResponse>('/users/me/access-tokens');
  return data;
}

export async function createAccessToken(payload: {
  name: string;
  can_access_private_items: boolean;
  note?: string;
}) {
  const { data } = await http.post<PersonalAccessTokenCreateResponse>('/users/me/access-tokens', payload);
  return data;
}

export async function revokeAccessToken(tokenId: number) {
  await http.delete(`/users/me/access-tokens/${tokenId}`);
}
