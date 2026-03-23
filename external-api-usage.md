# 外部程序接入说明

## 功能概览

系统支持用户创建“个人访问令牌（PAT）”，外部程序可通过标准 Bearer Token 调用现有接口。

调用方式：

```http
Authorization: Bearer <your_pat_token>
```

PAT 特点：
- 一个用户可创建多个令牌
- 令牌可命名、备注、单独撤销
- 默认不允许访问私密事项
- 创建时可勾选“允许此令牌访问私密事项”
- 令牌长期有效，直到手动撤销
- 新令牌只在创建时展示一次

## Web 端生成令牌

进入：`设置` -> `外部访问令牌`

可配置：
- 令牌名称
- 备注
- 是否允许访问私密事项

创建后请立即复制保存。系统不会再次明文展示该令牌。

## 可调用接口

当前 PAT 复用了现有用户接口权限模型。根据你的需求，外部程序可完整调用现有业务接口，包括：
- 事项列表与事项操作：`/items`
- 分类：`/categories`
- 标签：`/tags`
- 打卡记录：`/checkins`
- 日历聚合：`/calendar/*`
- 用户信息：`/users/me`

注意：
- 若 PAT 未开启“允许访问私密事项”，私密事项接口行为与未解锁隐私模式一致
- 若 PAT 已开启“允许访问私密事项”，则可直接访问私密事项，无需额外传 `X-Privacy-Token`
- PAT 仅用于业务数据访问，不允许调用隐私密码修改、隐私解锁、PAT 管理等账户敏感接口

## 常用接口示例

假设 API 地址为：

```text
http://localhost:8000/api/v1
```

### 1. 获取当前用户

```bash
curl -H "Authorization: Bearer <PAT>" \
  http://localhost:8000/api/v1/users/me
```

### 2. 获取事项列表

```bash
curl -H "Authorization: Bearer <PAT>" \
  http://localhost:8000/api/v1/items
```

### 3. 获取分类列表

```bash
curl -H "Authorization: Bearer <PAT>" \
  http://localhost:8000/api/v1/categories
```

### 4. 获取某个事项的打卡记录

```bash
curl -H "Authorization: Bearer <PAT>" \
  "http://localhost:8000/api/v1/checkins?item_id=1"
```

### 5. 创建打卡记录

注意 `checkin_at` 建议传带时区偏移的 ISO 时间，例如 `+08:00`。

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

### 6. 删除打卡记录

```bash
curl -X DELETE \
  -H "Authorization: Bearer <PAT>" \
  http://localhost:8000/api/v1/checkins/1
```

### 7. 获取某天完成情况

```bash
curl -H "Authorization: Bearer <PAT>" \
  "http://localhost:8000/api/v1/calendar/day?date=2026-03-22"
```

## Python 示例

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

## JavaScript 示例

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

## 安全建议

- 不要把 PAT 写死在公开仓库里
- 建议通过环境变量注入 PAT
- 不再使用的 PAT 应及时在设置页撤销
- 如外部程序不需要私密事项权限，不要勾选该权限

## 兼容性说明

- PAT 使用标准 `Authorization: Bearer <token>`
- 打卡时间请尽量传带时区偏移的 ISO 时间
- 私密事项访问能力由 PAT 自身权限决定，不依赖网页登录会话的隐私解锁状态
