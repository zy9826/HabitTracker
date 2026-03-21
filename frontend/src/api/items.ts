import { http } from './http';

export interface ItemSummary {
  id: number;
  name: string;
  description: string | null;
  category_name: string | null;
  color: string;
  is_private: boolean;
  status: string;
  created_at: string;
}

export interface ItemListResponse {
  items: ItemSummary[];
  total: number;
}

export interface CreateItemPayload {
  name: string;
  description?: string;
  category_name?: string;
  color: string;
  is_private: boolean;
}

export async function fetchItems() {
  const { data } = await http.get<ItemListResponse>('/items');
  return data;
}

export async function createItem(payload: CreateItemPayload) {
  const { data } = await http.post<ItemSummary>('/items', payload);
  return data;
}
