import { http } from './http';

export interface ItemSummary {
  id: number;
  name: string;
  description: string | null;
  category_id: number | null;
  category_name: string | null;
  tag_ids: number[];
  tag_names: string[];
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
  category_id?: number;
  category_name?: string;
  tag_ids: number[];
  color: string;
  is_private: boolean;
}

export interface UpdateItemPayload extends CreateItemPayload {}

export async function fetchItems() {
  const { data } = await http.get<ItemListResponse>('/items');
  return data;
}

export async function createItem(payload: CreateItemPayload) {
  const { data } = await http.post<ItemSummary>('/items', payload);
  return data;
}

export async function updateItem(itemId: number, payload: UpdateItemPayload) {
  const { data } = await http.put<ItemSummary>(`/items/${itemId}`, payload);
  return data;
}

export async function archiveItem(itemId: number) {
  const { data } = await http.patch<ItemSummary>(`/items/${itemId}/archive`);
  return data;
}

export async function activateItem(itemId: number) {
  const { data } = await http.patch<ItemSummary>(`/items/${itemId}/activate`);
  return data;
}
