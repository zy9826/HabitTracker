import { http } from './http';

export interface TagItem {
  id: number;
  name: string;
  color: string | null;
  created_at: string;
}

export interface TagPayload {
  name: string;
  color?: string;
}

interface TagListResponse {
  items: TagItem[];
  total: number;
}

export async function fetchTags() {
  const { data } = await http.get<TagListResponse>('/tags');
  return data;
}

export async function createTag(payload: TagPayload) {
  const { data } = await http.post<TagItem>('/tags', payload);
  return data;
}

export async function updateTag(tagId: number, payload: TagPayload) {
  const { data } = await http.put<TagItem>(`/tags/${tagId}`, payload);
  return data;
}

export async function deleteTag(tagId: number) {
  await http.delete(`/tags/${tagId}`);
}
