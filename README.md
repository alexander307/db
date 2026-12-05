# User Database API

REST API for managing users in the `user_db` MySQL database. Built with FastAPI, Pydantic V2, and SQLAlchemy.

## Password Hashing

Passwords are hashed using **bcrypt** (cost factor 12) via `passlib`. The hash format is `$2b$12$...`.

### Cross-language compatibility

The same bcrypt hash can be generated/verified in any language. Below are examples for common back-end languages.

#### Python

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Hash
hashed = pwd_context.hash("my_secret_password")
print(hashed)  # $2b$12$...

# Verify
is_valid = pwd_context.verify("my_secret_password", hashed)
print(is_valid)  # True
```

Install: `pip install passlib[bcrypt]`

---

#### JavaScript / Node.js

```bash
npm install bcrypt
```

```javascript
const bcrypt = require("bcrypt");

// Hash
const saltRounds = 12;
const hashed = await bcrypt.hash("my_secret_password", saltRounds);
console.log(hashed); // $2b$12$...

// Verify
const isValid = await bcrypt.compare("my_secret_password", hashed);
console.log(isValid); // true
```

---

#### PHP

```php
<?php
// Hash
$hash = password_hash("my_secret_password", PASSWORD_BCRYPT, ['cost' => 12]);
echo $hash; // $2y$12$...

// Verify
$isValid = password_verify("my_secret_password", $hash);
var_dump($isValid); // true
?>
```

> **Note:** PHP's `password_hash()` with `PASSWORD_BCRYPT` produces `$2y$` prefix instead of `$2b$`. Both are valid bcrypt and verify correctly with the same algorithm.

---

#### C# (.NET)

```bash
dotnet add package BCrypt.Net-Next
```

```csharp
using BCrypt.Net;

// Hash
string hashed = BCrypt.Net.BCrypt.HashPassword("my_secret_password", 12);
Console.WriteLine(hashed); // $2b$12$...

// Verify
bool isValid = BCrypt.Net.BCrypt.Verify("my_secret_password", hashed);
Console.WriteLine(isValid); // True
```

---

#### Java

```gradle
implementation 'org.mindrot:jbcrypt:0.4'
```

```java
import org.mindrot.jbcrypt.BCrypt;

// Hash
String hashed = BCrypt.hashpw("my_secret_password", BCrypt.gensalt(12));
System.out.println(hashed); // $2b$12$...

// Verify
boolean isValid = BCrypt.checkpw("my_secret_password", hashed);
System.out.println(isValid); // true
```

---

### Hash format

All bcrypt hashes follow the pattern:

```
$2b$12$<22-char salt><31-char hash>
```

| Component | Description |
|-----------|-------------|
| `$2b$`    | Algorithm identifier (bcrypt, $2b$ prefix) |
| `12`      | Cost factor (work factor), higher = slower but more secure |
| Next 22 chars | Random salt |
| Next 31 chars | The actual hash |

The backend API uses cost factor **12** — this is a good balance between security and performance (~250-500ms per hash on modern hardware).


## Prerequisites

- Python 3.11+
- Node.js 18+ (для генерации TypeScript типов)
- MySQL/MariaDB сервер

## Backend Setup

1. Установить Python зависимости:
   ```bash
   pip install -r requirements.txt
   ```

2. Инициализировать базу данных (создаёт БД и применяет миграции):
   ```bash
   python3 init_db.py
   ```

3. Заполнить тестовыми данными (опционально):
   ```bash
   python3 seed_users.py
   ```

4. Запустить API сервер:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

5. Открыть Swagger UI в браузере:
   ```
   http://localhost:8000/docs
   ```

## API Endpoints

| Method   | Path               | Description              |
|----------|--------------------|--------------------------|
| GET      | /users             | Список пользователей (пагинация) |
| GET      | /users/{id}        | Получить пользователя по ID |
| POST     | /users             | Создать нового пользователя |
| PUT      | /users/{id}        | Полный update пользователя |
| PATCH    | /users/{id}        | Частичный update пользователя |
| DELETE   | /users/{id}        | Удалить пользователя |
| GET      | /docs              | Swagger UI (интерактивная документация) |
| GET      | /openapi.json      | Raw OpenAPI JSON spec |
| GET      | /health            | Health check |

### Пагинация

Эндпоинт `GET /users` поддерживает пагинацию через query параметры:

- `limit` (default: 20, max: 100) — количество пользователей
- `offset` (default: 0) — сколько пропустить

Пример: `GET /users?limit=10&offset=20`

## Support Tickets

Support ticket system for user-admin communication. Regular users can only communicate with admins, not with each other.

### Architecture

```
User ──creates──> Ticket ──has──> TicketMessages
                  │                  │
                  │                  └──has──> Attachments (screenshots)
                  │
                  └──assigned to──> Admin (one admin per ticket)
```

**Key rules:**
- Only regular users (`role=user`) can create tickets
- Each ticket is assigned to one admin (`assigned_admin_id`)
- All admins can view all tickets
- Only the assigned admin can respond to a ticket
- Messages can contain text (up to 5000 chars) and screenshots (up to 10 MB each)
- Read status is tracked per user per ticket

### Database Schema

#### Table: `tickets`

| Column | Type | Constraints |
|--------|------|-------------|
| id | BigInteger | PK, auto-increment |
| user_id | BigInteger | FK → users.id, NOT NULL |
| assigned_admin_id | BigInteger | FK → users.id, nullable |
| status | String(20) | NOT NULL, default 'open', values: open/in_progress/closed |
| created_at | TIMESTAMP | NOT NULL, server default now() |
| updated_at | TIMESTAMP | NOT NULL, server default now(), onupdate now() |

#### Table: `ticket_messages`

| Column | Type | Constraints |
|--------|------|-------------|
| id | BigInteger | PK, auto-increment |
| ticket_id | BigInteger | FK → tickets.id, CASCADE DELETE |
| sender_id | BigInteger | FK → users.id, NOT NULL |
| text | String(5000) | nullable |
| created_at | TIMESTAMP | NOT NULL, server default now() |
| updated_at | TIMESTAMP | NOT NULL, server default now(), onupdate now() |

#### Table: `ticket_message_attachments`

| Column | Type | Constraints |
|--------|------|-------------|
| id | BigInteger | PK, auto-increment |
| message_id | BigInteger | FK → ticket_messages.id, CASCADE DELETE |
| url | String(1000) | NOT NULL |
| file_size | Integer | NOT NULL, <= 10,485,760 (10 MB) |
| sort_order | Integer | default 0 |

#### Table: `ticket_read_status`

| Column | Type | Constraints |
|--------|------|-------------|
| ticket_id | BigInteger | FK → tickets.id, CASCADE DELETE |
| user_id | BigInteger | FK → users.id, CASCADE DELETE |
| read_at | TIMESTAMP | nullable |
| PRIMARY KEY | (ticket_id, user_id) | Composite key |

### API Endpoints

#### Tickets

| Method | Path | Description |
|--------|------|-------------|
| GET | `/tickets/` | List tickets (filterable: user_id, status) |
| GET | `/tickets/{id}` | Get ticket by ID |
| POST | `/tickets/` | Create new ticket |
| PUT | `/tickets/{id}` | Update ticket (status, assign admin) |
| DELETE | `/tickets/{id}` | Delete ticket |

#### Ticket Messages

| Method | Path | Description |
|--------|------|-------------|
| GET | `/tickets/{id}/messages/` | List messages in ticket (paginated) |
| POST | `/tickets/{id}/messages/` | Add message to ticket |
| PUT | `/tickets/messages/{id}` | Update message text |
| DELETE | `/tickets/messages/{id}` | Delete message |

#### Message Attachments

| Method | Path | Description |
|--------|------|-------------|
| GET | `/tickets/messages/{id}/attachments/` | List attachments for message |
| POST | `/tickets/messages/{id}/attachments/` | Add attachment to message |
| PUT | `/tickets/attachments/{id}` | Update attachment |
| DELETE | `/tickets/attachments/{id}` | Delete attachment |

#### Read Status

| Method | Path | Description |
|--------|------|-------------|
| GET | `/tickets/{id}/read-status/` | List read statuses for ticket |
| POST | `/tickets/{id}/read-status/` | Mark ticket as read |

### Ticket Statuses

| Value | Description |
|-------|-------------|
| `open` | Ticket created, waiting for admin response |
| `in_progress` | Admin is working on the ticket |
| `closed` | Ticket resolved |

### Example Workflow

1. User creates a ticket: `POST /tickets/`
2. Admin views all tickets: `GET /tickets/?status=open`
3. Admin assigns themselves: `PUT /tickets/{id}` with `{"assigned_admin_id": 5}`
4. Admin changes status: `PUT /tickets/{id}` with `{"status": "in_progress"}`
5. Admin responds: `POST /tickets/{id}/messages/` with text and/or attachments
6. User marks ticket as read: `POST /tickets/{id}/read-status/`
7. Admin closes ticket: `PUT /tickets/{id}` with `{"status": "closed"}`

### TypeScript Types Generation

Для фронтенд-команд, которым нужны TypeScript типы:

1. Установить Node зависимости:
   ```bash
   npm install
   ```

2. Экспортировать OpenAPI spec:
   ```bash
   python3 export_openapi.py
   ```

3. Сгенерировать TypeScript типы:
   ```bash
   npm run generate-types
   ```

Это создаст `app/types/api-types.d.ts` из OpenAPI spec.

## Deployment

### Prerequisites

- Docker 24+
- Docker Compose v2+
- Domain name pointing to your server
- Root access to server

### Quick Start

1. Clone the repository:
   ```bash
   git clone <repo-url> && cd db
   ```

2. Copy environment file:
   ```bash
   cp .env.example .env
   ```

3. Edit `.env` with your values:
   ```bash
   DB_NAME=user_db
   DB_USER=parsik_user
   DB_PASSWORD=your_strong_password
   MYSQL_ROOT_PASSWORD=your_strong_root_password
   DOMAIN=example.com
   ADMIN_EMAIL=admin@example.com
   ```

4. Generate SSL certificate:
   ```bash
   sudo certbot certonly --standalone -d example.com -m admin@example.com --agree-tos --non-interactive
   ```

5. Start services:
   ```bash
   docker-compose up -d
   ```

6. Initialize database:
   ```bash
   docker-compose exec api python3 init_db.py
   ```

7. Verify:
   ```bash
   curl https://example.com/health
   ```

### Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │ HTTPS
       ▼
┌─────────────┐
│   Nginx     │  (reverse proxy + SSL)
└──────┬──────┘
       │ HTTP :8000
       ▼
┌─────────────┐
│  FastAPI    │  (gunicorn + uvicorn workers)
└──────┬──────┘
       │ TCP :3306
       ▼
┌─────────────┐
│   MySQL 8   │  (persistent volume)
└─────────────┘
```

### Full Documentation

See [docs/deployment.md](docs/deployment.md) for complete guide including:
- Nginx configuration details
- SSL setup with Let's Encrypt
- Backup and restore procedures
- Monitoring and logging
- Troubleshooting
- Production hardening

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── database.py          # SQLAlchemy engine, session, Base
│   ├── main.py              # FastAPI application entry point
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py          # SQLAlchemy User model
│   │   ├── ticket.py        # Ticket model (support tickets)
│   │   ├── ticket_message.py           # TicketMessage model
│   │   ├── ticket_message_attachment.py # TicketMessageAttachment model
│   │   └── ticket_read_status.py       # TicketReadStatus model
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── users.py         # FastAPI router with user CRUD endpoints
│   │   └── tickets.py       # FastAPI router with ticket CRUD endpoints
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py          # Pydantic V2 schemas for users
│   │   ├── ticket.py        # Pydantic schemas for tickets and messages
│   │   └── ticket_read_status.py # Pydantic schemas for read status
│   └── types/               # Generated TypeScript types
│       └── api-types.d.ts
├── alembic/                 # Alembic migration scripts
├── alembic.ini              # Alembic configuration
├── export_openapi.py        # Script to export OpenAPI JSON spec
├── init_db.py               # Database initialization script
├── package.json             # Node.js config for type generation
├── requirements.txt         # Python dependencies
├── seed_users.py            # Seed data script
└── openapi.json             # Generated OpenAPI spec (output)
```
