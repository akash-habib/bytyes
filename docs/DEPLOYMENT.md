# Deployment Guide

## Production Deployment

### Prerequisites

- Python 3.11+
- Docker (optional)
- Reverse proxy (nginx/Caddy)
- SSL certificate
- Google Gemini API key
- Domain name

## Option 1: Docker Deployment

### 1. Prepare Environment

```bash
# Clone repository
git clone <repository-url>
cd bytyes

# Create production .env
cp .env.example .env
nano .env  # Edit with production values
```

### 2. Production Environment Variables

```bash
# .env
GEMINI_API_KEY=your_production_api_key
APP_ENV=production
DEBUG=False
LOG_LEVEL=WARNING
HOST=0.0.0.0
PORT=8000
```

### 3. Build and Run

```bash
# Build image
docker build -t ai-storybook:latest .

# Run container
docker run -d \
  --name ai-storybook \
  -p 8000:8000 \
  --env-file .env \
  -v $(pwd)/storage:/app/storage \
  -v $(pwd)/logs:/app/logs \
  --restart unless-stopped \
  ai-storybook:latest
```

Or use Docker Compose:

```bash
docker-compose up -d
```

### 4. Configure Nginx

```nginx
server {
    listen 80;
    server_name api.yourdomain.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts for long-running requests
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
        
        # File upload size
        client_max_body_size 10M;
    }
    
    # Health check
    location /api/v1/health {
        access_log off;
        proxy_pass http://localhost:8000;
    }
}
```

## Option 2: Direct Deployment

### 1. System Setup

```bash
# Install system dependencies
sudo apt update
sudo apt install python3.11 python3.11-venv nginx supervisor

# Create application user
sudo useradd -m -s /bin/bash storybook
sudo su - storybook
```

### 2. Application Setup

```bash
# Clone and setup
git clone <repository-url> ~/ai-storybook
cd ~/ai-storybook

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
nano .env  # Edit with production values

# Create directories
mkdir -p storage/pdfs storage/temp logs
```

### 3. Supervisor Configuration

Create `/etc/supervisor/conf.d/storybook.conf`:

```ini
[program:storybook]
command=/home/storybook/ai-storybook/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
directory=/home/storybook/ai-storybook
user=storybook
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/storybook/ai-storybook/logs/supervisor.log
environment=PATH="/home/storybook/ai-storybook/venv/bin"
```

Start service:

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start storybook
```

## Option 3: Cloud Platform Deployment

### AWS EC2

1. Launch EC2 instance (Ubuntu 22.04, t3.medium or larger)
2. Configure security group (allow 80, 443, 22)
3. Follow "Direct Deployment" steps
4. Set up Elastic IP
5. Configure Route 53 for DNS

### Google Cloud Run

1. Build container:
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/ai-storybook
```

2. Deploy:
```bash
gcloud run deploy ai-storybook \
  --image gcr.io/PROJECT_ID/ai-storybook \
  --platform managed \
  --region us-central1 \
  --set-env-vars GEMINI_API_KEY=xxx \
  --max-instances 10 \
  --timeout 300
```

### Heroku

1. Create `Procfile`:
```
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

2. Deploy:
```bash
heroku create your-app-name
heroku config:set GEMINI_API_KEY=xxx
git push heroku main
```

## Monitoring & Maintenance

### 1. Health Monitoring

Setup monitoring for:
- `/api/v1/health` endpoint
- Response times
- Error rates
- Storage usage

### 2. Logging

Configure log rotation:

```bash
# /etc/logrotate.d/storybook
/home/storybook/ai-storybook/logs/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 storybook storybook
    sharedscripts
    postrotate
        systemctl reload supervisor
    endscript
}
```

### 3. Backups

Backup storage directory regularly:

```bash
# Daily backup script
#!/bin/bash
tar -czf /backups/storage-$(date +%Y%m%d).tar.gz /home/storybook/ai-storybook/storage/
# Keep only 30 days
find /backups -name "storage-*.tar.gz" -mtime +30 -delete
```

### 4. Updates

```bash
cd ~/ai-storybook
git pull
source venv/bin/activate
pip install -r requirements.txt
sudo supervisorctl restart storybook
```

## Security Checklist

- [ ] Use HTTPS with valid SSL certificate
- [ ] Set `DEBUG=False` in production
- [ ] Configure proper CORS origins
- [ ] Implement rate limiting
- [ ] Regular security updates
- [ ] Secure API keys (use secrets manager)
- [ ] File upload validation
- [ ] Regular backups
- [ ] Monitor logs for suspicious activity
- [ ] Set up firewall rules

## Performance Optimization

1. **Use multiple workers**
   ```bash
   uvicorn app.main:app --workers 4
   ```

2. **Enable caching** (implement Redis)

3. **Use CDN for static files**

4. **Database optimization** (if implementing DB)

5. **Load balancing** (for high traffic)

## Troubleshooting

### Service won't start
```bash
# Check logs
tail -f logs/app.log
sudo supervisorctl tail -f storybook

# Check port availability
sudo netstat -tlnp | grep 8000
```

### High memory usage
- Reduce worker count
- Check for memory leaks
- Monitor with `htop`

### Slow response times
- Check Gemini API latency
- Review logs for bottlenecks
- Consider caching

## Cost Optimization

1. **Gemini API**: Monitor usage, implement caching
2. **Storage**: Regular cleanup of old files
3. **Compute**: Right-size instances
4. **CDN**: Cache static content

## Scaling Considerations

### Horizontal Scaling
- Use load balancer
- Shared storage (S3/GCS)
- Database for templates
- Redis for caching

### Vertical Scaling
- Increase CPU/RAM
- More worker processes
- Optimize database queries

## Support

For deployment issues:
- Check logs: `logs/app.log`, `logs/error.log`
- Review documentation
- Contact support team
