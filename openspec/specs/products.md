# Products & Subscriptions

## Description
REST API for managing products with images and subscription plans. Users can subscribe to products with different plan types.

## Database Schema

### Table: `products`

| Column | Type | Constraints |
|--------|------|-------------|
| id | BigInteger | PK, auto-increment |
| name | String(255) | NOT NULL |
| description | String(2000) | nullable |
| created_at | TIMESTAMP | NOT NULL, server default now() |
| updated_at | TIMESTAMP | NOT NULL, server default now(), onupdate now() |

### Table: `product_images`

| Column | Type | Constraints |
|--------|------|-------------|
| id | BigInteger | PK, auto-increment |
| product_id | BigInteger | FK → products.id, CASCADE DELETE |
| url | String(1000) | NOT NULL |
| sort_order | Integer | NOT NULL, default 0 |

### Table: `subscription_plans`

| Column | Type | Constraints |
|--------|------|-------------|
| id | BigInteger | PK, auto-increment |
| product_id | BigInteger | FK → products.id, CASCADE DELETE |
| plan_type | String(20) | NOT NULL |
| duration_days | Integer | NOT NULL, > 0 |
| price | Integer | NOT NULL, >= 0 |

### Table: `user_subscriptions`

| Column | Type | Constraints |
|--------|------|-------------|
| id | BigInteger | PK, auto-increment |
| user_id | BigInteger | FK → users.id, CASCADE DELETE |
| product_id | BigInteger | FK → products.id, CASCADE DELETE |
| plan_id | BigInteger | FK → subscription_plans.id, CASCADE DELETE |
| start_date | TIMESTAMP | NOT NULL, server default now() |
| end_date | TIMESTAMP | NOT NULL |
| status | String(20) | NOT NULL, default 'active' |

## API Endpoints

### Products

| Method | Path | Description |
|--------|------|-------------|
| GET | `/products/` | List products (paginated) |
| GET | `/products/{id}` | Get product with images |
| POST | `/products/` | Create product |
| PUT | `/products/{id}` | Update product |
| DELETE | `/products/{id}` | Delete product |

### Product Images

| Method | Path | Description |
|--------|------|-------------|
| GET | `/products/{id}/images/` | List images for product |
| POST | `/products/{id}/images/` | Add image to product |
| PUT | `/products/images/{id}` | Update image |
| DELETE | `/products/images/{id}` | Delete image |

### Subscription Plans

| Method | Path | Description |
|--------|------|-------------|
| GET | `/products/{id}/plans/` | List plans for product |
| POST | `/products/{id}/plans/` | Create plan |
| PUT | `/products/plans/{id}` | Update plan |
| DELETE | `/products/plans/{id}` | Delete plan |

### User Subscriptions

| Method | Path | Description |
|--------|------|-------------|
| GET | `/products/subscriptions/` | List subscriptions (filterable: user_id, product_id, status) |
| GET | `/products/subscriptions/{id}` | Get subscription |
| POST | `/products/subscriptions/` | Create subscription |
| PUT | `/products/subscriptions/{id}` | Update subscription |
| DELETE | `/products/subscriptions/{id}` | Delete subscription |

## Plan Types

| Value | Description |
|-------|-------------|
| `day` | Daily subscription |
| `week` | Weekly subscription |
| `month` | Monthly subscription |
| `year` | Yearly subscription |
| `demo` | Free trial subscription |

## Subscription Status

| Value | Description |
|-------|-------------|
| `active` | Subscription is active |
| `expired` | Subscription has expired |
| `cancelled` | Subscription was cancelled |

## Cascade Behavior

Deleting a product cascades to:
- All its images (`product_images`)
- All its plans (`subscription_plans`)
- All user subscriptions referencing the product (`user_subscriptions`)
