# Deployment Guide

Complete guide for deploying the User Database API on a production server.

## Prerequisites

- **OS**: Ubuntu 22.04 LTS (recommended) or any Linux distribution
- **Docker**: 24.0+
- **Docker Compose**: 2.20+
- **Domain name**: pointing to your server's IP
- **Root access**: to the server

## Quick Start

### 1. Clone the Repository

```bash
git clone <your-repo-url> && cd db
```

### 2. Configure Environment

```bash
cp .env.example .env
nano .env
```

Edit the following values:

```bash
# Database
DB_NAME=user_db
DB_USER=parsik_user
DB_PASSWORD=change_me_to_strong_password
MYSQL_ROOT_PASSWORD=change_me_to_strong_root_password

# Domain (your actual domain)
DOMAIN=example.com
ADMIN_EMAIL=admin@example.com
```

### 3. Start Services

```bash
docker-compose up -d
```

### 4. Initialize Database

```bash
docker-compose exec api python3 init_db.py
```

### 5. Seed Test Data (Optional)

```bash
docker-compose exec api python3 seed_users.py
```

### 6. Verify

```bash
curl https://example.com/health
# Expected: {"status":"ok"}
```

## Full Setup with SSL

### 1. Server Preparation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# Install UFW firewall
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 2. Clone and Configure

```bash
git clone <your-repo-url> && cd db
cp .env.example .env
nano .env  # Edit with your values
```

### 3. Generate SSL Certificate

```bash
# Install certbot
sudo apt install certbot -y

# Generate certificate (standalone mode)
sudo certbot certonly --standalone -d example.com -m admin@example.com --agree-tos --non-interactive

# Verify certificates
sudo ls /etc/letsencrypt/live/example.com/
```

### 4. Prepare Nginx SSL Directory

```bash
# Create symlinks to Let's Encrypt certificates
sudo mkdir -p nginx/ssl/${DOMAIN}
sudo ln -sf /etc/letsencrypt/live/${DOMAIN}/fullchain.pem nginx/ssl/${DOMAIN}/fullchain.pem
sudo ln -sf /etc/letsencrypt/live/${DOMAIN}/privkey.pem nginx/ssl/${DOMAIN}/privkey.pem
```

### 5. Build and Run

```bash
docker-compose up -d --build
```

### 6. Initialize Database

```bash
docker-compose exec api python3 init_db.py
```

### 7. Verify Everything

```bash
# Check services
docker-compose ps

# Check logs
docker-compose logs -f

# Test health endpoint
curl https://example.com/health

# Test Swagger UI
curl -I https://example.com/docs
```

## Nginx Configuration

The Nginx configuration is in `nginx/default.conf`. Key features:

- **HTTPS only** - HTTP redirects to HTTPS
- **Security headers** - HSTS, X-Frame-Options, X-Content-Type-Options
- **Gzip compression** - for text responses
- **File upload limit** - 10MB (for message attachments)
- **Proxy timeouts** - 60 seconds

### Update Domain in Nginx Config

```bash
# Edit the config
nano nginx/default.conf

# Replace all occurrences of ${DOMAIN} with your actual domain
sed -i "s/\${DOMAIN}/example.com/g" nginx/default.conf

# Restart nginx
docker-compose restart nginx
```

## SSL Auto-Renewal

Let's Encrypt certificates expire every 90 days. Set up auto-renewal:

```bash
# Edit crontab
crontab -e

# Add this line (renew at 2 AM daily)
0 2 * * * certbot renew --quiet --deploy-hook "docker-compose restart nginx"
```

## Backup Strategy

### Manual Backup

```bash
# Create backup
docker exec mysql mysqldump -u ${DB_USER} -p${DB_PASSWORD} ${DB_NAME} > backup.sql

# Compress
gzip backup.sql
```

### Automated Backup

```bash
# Make backup script executable
chmod +x scripts/backup.sh

# Add to crontab (daily at 2 AM)
crontab -e

# Add this line
0 2 * * * /path/to/db/scripts/backup.sh
```

### Restore from Backup

```bash
# Stop services
docker-compose down

# Remove existing data
docker volume rm db_mysql_data

# Create new volume with restored data
docker run --rm -v mysql_data:/var/lib/mysql -v $(pwd):/backup alpine \
    bash -c "cd /var/lib/mysql && rm -rf * && gunzip -c /backup/backup.sql.gz | mysql -u root -p${MYSQL_ROOT_PASSWORD} ${DB_NAME}"

# Start services
docker-compose up -d
```

## Monitoring

### Check Container Status

```bash
docker-compose ps
```

### View Logs

```bash
# All services
docker-compose logs

# Specific service
docker-compose logs -f api
docker-compose logs -f mysql
docker-compose logs -f nginx
```

### Resource Usage

```bash
docker stats
```

### Disk Usage

```bash
docker system df
```

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs api

# Rebuild
docker-compose down
docker-compose up -d --build
```

### Database Connection Refused

```bash
# Check if MySQL is healthy
docker-compose ps

# Check MySQL logs
docker-compose logs mysql

# Wait for MySQL to be ready
docker-compose restart mysql
sleep 30
docker-compose restart api
```

### SSL Certificate Issues

```bash
# Test certificate
openssl s_client -connect example.com:443 -servername example.com

# Renew certificate
sudo certbot renew --force-renewal

# Restart nginx
docker-compose restart nginx
```

### Port Already in Use

```bash
# Check what's using port 80
sudo lsof -i :80

# Stop conflicting service
sudo systemctl stop nginx  # or whatever is using the port
```

## Production Hardening

### 1. Change Default Passwords

```bash
# Edit .env with strong passwords
nano .env
```

### 2. Enable Firewall

```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 3. Disable Root SSH Login

```bash
sudo nano /etc/ssh/sshd_config
# Set: PermitRootLogin no
sudo systemctl restart sshd
```

### 4. Set Up Fail2Ban

```bash
sudo apt install fail2ban -y
sudo systemctl enable fail2ban
```

### 5. Regular Updates

```bash
# Update Docker images monthly
docker-compose pull
docker-compose up -d
```

## Environment Variables Reference

| Variable | Description | Default |
|----------|-------------|---------|
| `DB_NAME` | Database name | `user_db` |
| `DB_USER` | Database user | `parsik_user` |
| `DB_PASSWORD` | Database password | *(required)* |
| `MYSQL_ROOT_PASSWORD` | MySQL root password | *(required)* |
| `MYSQL_PORT` | MySQL host port | `3306` |
| `API_PORT` | API host port | `8000` |
| `DOMAIN` | Domain name | `example.com` |
| `ADMIN_EMAIL` | Admin email for SSL | `admin@example.com` |
| `ALLOWED_ORIGINS` | CORS allowed origins | *(optional)* |

## Useful Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f

# Restart services
docker-compose restart

# Execute command in container
docker-compose exec api python3 -m pytest

# Backup database
docker-compose exec mysql mysqldump -u ${DB_USER} -p${DB_PASSWORD} ${DB_NAME} > backup.sql

# Restore database
docker exec -i mysql mysql -u ${DB_USER} -p${DB_PASSWORD} ${DB_NAME} < backup.sql

# Update and rebuild
docker-compose down
docker pull
docker-compose up -d --build
```
