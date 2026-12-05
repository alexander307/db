# Users

## Description
REST API for managing users in a MySQL database. Supports CRUD operations with pagination and role-based access.

## Database Schema

### Table: `users`

| Column | Type | Constraints |
|--------|------|-------------|
| id | BigInteger | PK, auto-increment |
| login | String(64) | NOT NULL, unique, indexed |
| password | String(255) | NOT NULL (bcrypt hashed) |
| email | String(255) | NOT NULL, unique, indexed |
| phone | String(20) | nullable, unique, indexed |
| last_name | String(100) | NOT NULL |
| first_name | String(100) | NOT NULL |
| middle_name | String(100) | nullable |
| birth_date | Date | nullable, indexed |
| avatar_url | String(500) | nullable |
| address | String(500) | nullable |
| is_active | Boolean | NOT NULL, default true |
| role | String(20) | NOT NULL, default 'user', values: user/admin |
| created_at | TIMESTAMP | NOT NULL, server default now() |
| updated_at | TIMESTAMP | NOT NULL, server default now(), onupdate now() |
| last_login_at | TIMESTAMP | nullable |

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/users/` | List users (paginated, limit/offset) |
| GET | `/users/{id}` | Get user by ID |
| POST | `/users/` | Create user (password auto-hashed with bcrypt) |
| PUT | `/users/{id}` | Full update |
| PATCH | `/users/{id}` | Partial update |
| DELETE | `/users/{id}` | Delete user |

## Security

- Passwords are hashed using **bcrypt** with cost factor 12 via `passlib`.
- Plain-text passwords are never stored.
- The password field is excluded from all response schemas.

## Plan Types

| Value | Description |
|-------|-------------|
| `user` | Regular user |
| `admin` | Administrator |
