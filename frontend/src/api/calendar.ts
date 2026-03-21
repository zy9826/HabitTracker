import { http } from './http';

export interface CalendarCompletedItem {
  item_id: number;
  item_name: string;
  category_name: string | null;
  color: string;
  latest_checkin_at: string;
  count_value: number | null;
  duration_minutes: number | null;
  note: string | null;
}

export interface CalendarDayResponse {
  date: string;
  active_item_count: number;
  completed_item_count: number;
  total_checkins: number;
  completed_items: CalendarCompletedItem[];
}

export interface CalendarEvent {
  title: string;
  start: string;
  color: string;
  item_id: number;
  count: number;
}

export interface CalendarRangeResponse {
  start_date: string;
  end_date: string;
  events: CalendarEvent[];
}

export interface CalendarItemRangeRow {
  checkin_date: string;
  checkin_count: number;
  total_count_value: number;
  total_duration_minutes: number;
  latest_checkin_at: string;
  notes: string[];
}

export interface CalendarItemRangeResponse {
  item_id: number;
  item_name: string;
  category_name: string | null;
  color: string;
  start_date: string;
  end_date: string;
  completed_days: number;
  total_checkins: number;
  total_duration_minutes: number;
  rows: CalendarItemRangeRow[];
}

export async function fetchCalendarDay(date: string) {
  const { data } = await http.get<CalendarDayResponse>('/calendar/day', {
    params: { date },
  });
  return data;
}

export async function fetchCalendarRange(startDate: string, endDate: string) {
  const { data } = await http.get<CalendarRangeResponse>('/calendar/range', {
    params: { start_date: startDate, end_date: endDate },
  });
  return data;
}

export async function fetchCalendarItemRange(itemId: number, startDate: string, endDate: string) {
  const { data } = await http.get<CalendarItemRangeResponse>('/calendar/item-range', {
    params: {
      item_id: itemId,
      start_date: startDate,
      end_date: endDate,
    },
  });
  return data;
}
