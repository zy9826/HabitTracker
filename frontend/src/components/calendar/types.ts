import type { ItemSummary } from '../../api/items';

export type CategoryGroup = {
  key: string;
  label: string;
  items: ItemSummary[];
  checked: boolean;
  indeterminate: boolean;
};

export type DayTableRow = {
  item_id: number;
  item_name: string;
  category_name: string;
  latest_checkin_at: string;
  latestCheckinAtLabel: string;
  duration_minutes: number | null;
  durationLabel: number | '-';
  count_value: number | null;
  countLabel: number | '-';
  note: string | null;
  noteLabel: string;
};

export type ItemRangeRow = {
  checkin_date: string;
  checkin_count: number;
  total_count_value: number | null;
  totalCountLabel: number | '-';
  total_duration_minutes: number | null;
  totalDurationLabel: number | '-';
  latest_checkin_at: string | null;
  latestCheckinAtLabel: string;
  notes: string[];
  notesLabel: string;
};

export type QuickCheckinFormState = {
  checkin_at: string;
  count_value: number | undefined;
  duration_minutes: number | undefined;
  note: string;
};
