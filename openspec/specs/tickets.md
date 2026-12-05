# Tickets & Support

## Description
Support ticket system for user-admin communication. Regular users can only communicate with admins, not with each other.

## Database Schema

### Table: `tickets`

| Column | Type | Constraints |
|--------|------|-------------|
| id | BigInteger | PK, auto-increment |
| user_id | BigInteger | FK → users.id, NOT NULL |
| assigned_admin_id | BigInteger | FK → users.id, nullable |
| status | String(20) | NOT NULL, default 'open', values: open/in_progress/closed |
| created_at | TIMESTAMP | NOT NULL, server default now() |
| updated_at | TIMESTAMP | NOT NULL, server default now(), onupdate now() |

### Table: `ticket_messages`

| Column | Type | Constraints |
|--------|------|-------------|
| id | BigInteger | PK, auto-increment |
| ticket_id | BigInteger | FK → tickets.id, CASCADE DELETE |
| sender_id | BigInteger | FK → users.id, NOT NULL |
| text | String(5000) | nullable |
| created_at | TIMESTAMP | NOT NULL, server default now() |
| updated_at | TIMESTAMP | NOT NULL, server default now(), onupdate now() |

### Table: `ticket_message_attachments`

| Column | Type | Constraints |
|--------|------|-------------|
| id | BigInteger | PK, auto-increment |
| message_id | BigInteger | FK → ticket_messages.id, CASCADE DELETE |
| url | String(1000) | NOT NULL |
| file_size | Integer | NOT NULL, <= 10,485,760 (10 MB) |
| sort_order | Integer | default 0 |

### Table: `ticket_read_status`

| Column | Type | Constraints |
|--------|------|-------------|
| ticket_id | BigInteger | FK → tickets.id, CASCADE DELETE |
| user_id | BigInteger | FK → users.id, CASCADE DELETE |
| read_at | TIMESTAMP | nullable |
| PRIMARY KEY | (ticket_id, user_id) | Composite key |

## API Endpoints

### Tickets

| Method | Path | Description |
|--------|------|-------------|
| GET | `/tickets/` | List tickets (filterable: user_id, status) |
| GET | `/tickets/{id}` | Get ticket by ID |
| POST | `/tickets/` | Create new ticket |
| PUT | `/tickets/{id}` | Update ticket (status, assign admin) |
| DELETE | `/tickets/{id}` | Delete ticket |

### Ticket Messages

| Method | Path | Description |
|--------|------|-------------|
| GET | `/tickets/{id}/messages/` | List messages in ticket (paginated) |
| POST | `/tickets/{id}/messages/` | Add message to ticket |
| PUT | `/tickets/messages/{id}` | Update message text |
| DELETE | `/tickets/messages/{id}` | Delete message |

### Message Attachments

| Method | Path | Description |
|--------|------|-------------|
| GET | `/tickets/messages/{id}/attachments/` | List attachments for message |
| POST | `/tickets/messages/{id}/attachments/` | Add attachment to message |
| PUT | `/tickets/attachments/{id}` | Update attachment |
| DELETE | `/tickets/attachments/{id}` | Delete attachment |

### Read Status

| Method | Path | Description |
|--------|------|-------------|
| GET | `/tickets/{id}/read-status/` | List read statuses for ticket |
| POST | `/tickets/{id}/read-status/` | Mark ticket as read |

## Ticket Statuses

| Value | Description |
|-------|-------------|
| `open` | Ticket created, waiting for admin response |
| `in_progress` | Admin is working on the ticket |
| `closed` | Ticket resolved |

## Constraints

- Only regular users (`role=user`) can create tickets
- Each ticket is assigned to one admin (`assigned_admin_id`)
- All admins can view all tickets
- Only the assigned admin can respond to a ticket
- Messages can contain text (up to 5000 chars) and screenshots (up to 10 MB each)
- Read status is tracked per user per ticket

## Cascade Behavior

Deleting a ticket cascades to:
- All its messages (`ticket_messages`)
- All message attachments (`ticket_message_attachments`)
- All read statuses (`ticket_read_status`)
