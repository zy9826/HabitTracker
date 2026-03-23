# Habit Tracker External API Reference

## Base URL and Auth

- Default base URL: `http://localhost:8000/api/v1`
- Auth header:

```http
Authorization: Bearer <your_pat_token>
```

## PAT constraints

- A user can create multiple PATs.
- PATs can be named, noted, and revoked individually.
- PATs are shown in plaintext only once when created.
- PATs are long-lived until revoked.
- PATs may optionally include private-item access.
- PATs are for business data access only.
- PATs must not be used for:
  - privacy password modification
  - privacy unlock
  - PAT management

## Private item behavior

- If the PAT does not allow private items, API behavior matches a locked privacy state.
- If the PAT allows private items, private items are directly accessible.
- Do not depend on `X-Privacy-Token` for PAT integrations.

## Supported endpoint groups

### `GET /users/me`

Return current user info for the PAT owner.

### `/items`

Use for item list and item operations.

Common usage:
- `GET /items`

### `/categories`

Use for category list and category operations.

Common usage:
- `GET /categories`

### `/tags`

Use for tag list and tag operations.

Common usage:
- `GET /tags`

### `/checkins`

Use for checkin history and write operations.

Common usage:
- `GET /checkins?item_id=1`
- `POST /checkins`
- `DELETE /checkins/1`

Create checkin body:

```json
{
  "item_id": 1,
  "checkin_at": "2026-03-22T20:30:00+08:00",
  "count_value": 1,
  "duration_minutes": 25,
  "note": "external api checkin"
}
```

Field notes:
- `item_id`: required
- `checkin_at`: required, prefer timezone-aware ISO datetime
- `count_value`: optional
- `duration_minutes`: optional
- `note`: optional

### `/calendar/*`

Use for aggregated calendar views.

Common usage:
- `GET /calendar/day?date=2026-03-22`

## Canonical examples

### Curl: current user

```bash
curl -H "Authorization: Bearer <PAT>" \
  http://localhost:8000/api/v1/users/me
```

### Curl: list items

```bash
curl -H "Authorization: Bearer <PAT>" \
  http://localhost:8000/api/v1/items
```

### Curl: list categories

```bash
curl -H "Authorization: Bearer <PAT>" \
  http://localhost:8000/api/v1/categories
```

### Curl: list checkins for one item

```bash
curl -H "Authorization: Bearer <PAT>" \
  "http://localhost:8000/api/v1/checkins?item_id=1"
```

### Curl: create checkin

```bash
curl -X POST \
  -H "Authorization: Bearer <PAT>" \
  -H "Content-Type: application/json" \
  -d '{
    "item_id": 1,
    "checkin_at": "2026-03-22T20:30:00+08:00",
    "count_value": 1,
    "duration_minutes": 25,
    "note": "external api checkin"
  }' \
  http://localhost:8000/api/v1/checkins
```

### Curl: delete checkin

```bash
curl -X DELETE \
  -H "Authorization: Bearer <PAT>" \
  http://localhost:8000/api/v1/checkins/1
```

### Curl: calendar day

```bash
curl -H "Authorization: Bearer <PAT>" \
  "http://localhost:8000/api/v1/calendar/day?date=2026-03-22"
```

## Client templates

### Python

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"
PAT = "your_pat_token"
HEADERS = {"Authorization": f"Bearer {PAT}"}

items = requests.get(f"{BASE_URL}/items", headers=HEADERS, timeout=10)
items.raise_for_status()
print(items.json())

payload = {
    "item_id": 1,
    "checkin_at": "2026-03-22T20:30:00+08:00",
    "count_value": 1,
    "duration_minutes": 15,
    "note": "python client",
}
checkin = requests.post(f"{BASE_URL}/checkins", headers=HEADERS, json=payload, timeout=10)
checkin.raise_for_status()
print(checkin.json())
```

### JavaScript

```javascript
const baseUrl = 'http://localhost:8000/api/v1';
const token = 'your_pat_token';

const headers = {
  Authorization: `Bearer ${token}`,
  'Content-Type': 'application/json',
};

const itemsResponse = await fetch(`${baseUrl}/items`, { headers });
const items = await itemsResponse.json();
console.log(items);

const checkinResponse = await fetch(`${baseUrl}/checkins`, {
  method: 'POST',
  headers,
  body: JSON.stringify({
    item_id: 1,
    checkin_at: '2026-03-22T20:30:00+08:00',
    count_value: 1,
    duration_minutes: 20,
    note: 'js client',
  }),
});

console.log(await checkinResponse.json());
```

## Security guidance

- Do not hardcode the PAT in public repositories.
- Prefer environment variables or secret managers.
- Revoke unused PATs promptly.
- If private-item access is not needed, keep that permission disabled.
