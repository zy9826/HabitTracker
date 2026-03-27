const pad = (value: number) => String(value).padStart(2, '0');

function buildDateFromParts(value: string) {
  const normalized = value.trim().replace(' ', 'T');
  const [datePart, timePart = '00:00:00'] = normalized.split('T');
  const [year, month, day] = datePart.split('-').map(Number);
  const [hour = 0, minute = 0, second = 0] = timePart.split(':').map(Number);
  return new Date(year, month - 1, day, hour, minute, second);
}

export function parseApiDateTime(value: string | Date) {
  if (value instanceof Date) {
    return new Date(value);
  }

  const hasTimezone = /(?:Z|[+-]\d{2}:\d{2})$/i.test(value);
  return new Date(hasTimezone ? value : `${value}Z`);
}

export function formatLocalDate(value: string | Date = new Date()) {
  const date = value instanceof Date ? value : parseApiDateTime(value);
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

export function formatLocalDateTime(value: string | Date) {
  const date = value instanceof Date ? value : parseApiDateTime(value);
  return `${formatLocalDate(date)} ${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}`;
}

export function formatDateTimeInputValue(value: string | Date = new Date()) {
  const date = value instanceof Date ? value : parseApiDateTime(value);
  return `${formatLocalDate(date)}T${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}`;
}

export function formatDateTimeInputValueForDate(dateValue: string, timeSource: Date = new Date()) {
  const date = buildDateFromParts(dateValue);
  date.setHours(timeSource.getHours(), timeSource.getMinutes(), timeSource.getSeconds(), 0);
  return formatDateTimeInputValue(date);
}

function formatTimezoneOffset(date: Date) {
  const totalMinutes = -date.getTimezoneOffset();
  const sign = totalMinutes >= 0 ? '+' : '-';
  const absoluteMinutes = Math.abs(totalMinutes);
  const hours = Math.floor(absoluteMinutes / 60);
  const minutes = absoluteMinutes % 60;
  return `${sign}${pad(hours)}:${pad(minutes)}`;
}

export function toApiDateTime(value: string) {
  const date = buildDateFromParts(value);
  return `${formatLocalDate(date)}T${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}${formatTimezoneOffset(date)}`;
}
