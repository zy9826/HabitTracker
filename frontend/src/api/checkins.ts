import { http } from './http';

export interface CheckinItem {
  id: number;
  item_id: number;
  checkin_at: string;
  checkin_date: string;
  count_value: number | null;
  duration_minutes: number | null;
  note: string | null;
}

export interface CheckinListResponse {
  items: CheckinItem[];
  total: number;
}

export interface CreateCheckinPayload {
  item_id: number;
  checkin_at: string;
  count_value?: number;
  duration_minutes?: number;
  note?: string;
}

export async function createCheckin(payload: CreateCheckinPayload) {
  const { data } = await http.post('/checkins', payload);
  return data;
}

export async function fetchCheckins(itemId: number) {
  const { data } = await http.get<CheckinListResponse>('/checkins', {
    params: { item_id: itemId },
  });
  return data;
}

export async function deleteCheckin(checkinId: number) {
  await http.delete(`/checkins/${checkinId}`);
}
