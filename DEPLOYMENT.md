# 🚀 Deployment Guide

This guide covers deploying your Telegram AI bot in production environments.

## 📋 Table of Contents

1. [Simple Deployment (Screen/Tmux)](#simple-deployment)
2. [Systemd Service (Recommended)](#systemd-service)
3. [Docker Deployment](#docker-deployment)
4. [Cloud Deployment](#cloud-deployment)

---

## 1. Simple Deployment (Screen/Tmux)

### Using Screen

```bash
# Install screen
sudo apt install screen

# Start a new screen session
screen -S telegram-bot

# Navigate to bot directory
cd /path/to/bot

# Run the bot
python3 telegram_bot.py

# Detach from screen: Press Ctrl+A then D

# Reattach to screen
screen -r telegram-bot

# List all screens
screen -ls
```

### Using Tmux

```bash
# Install tmux
sudo apt install tmux

# Start new session
tmux new -s telegram-bot

# Run the bot
python3 telegram_bot.py

# Detach: Press Ctrl+B then D

# Reattach
tmux attach -t telegram-bot
```

---

## 2. Systemd Service (Recommended)

### Setup Steps

1. **Create log directory**
```bash
sudo mkdir -p /var/log/telegram-bot
sudo chown $USER:$USER /var/log/telegram-bot
```

2. **Edit service file**
```bash
nano telegram-bot.service
```

Update these lines:
```ini
User=YOUR_USERNAME          # Your Linux username
Group=YOUR_USERNAME         # Your Linux group
WorkingDirectory=/full/path/to/bot  # Full path to bot directory
```

3. **Copy service file**
```bash
sudo cp telegram-bot.service /etc/systemd/system/
```

4. **Reload systemd**
```bash
sudo systemctl daemon-reload
```

5. **Enable and start service**
```bash
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
```

### Managing the Service

```bash
# Check status
sudo systemctl status telegram-bot

# Start service
sudo systemctl start telegram-bot

# Stop service
sudo systemctl stop telegram-bot

# Restart service
sudo systemctl restart telegram-bot

# View logs
sudo journalctl -u telegram-bot -f

# View recent logs
sudo journalctl -u telegram-bot --since "10 minutes ago"

# Disable service
sudo systemctl disable telegram-bot
```

### Troubleshooting Systemd

If the service fails to start:

```bash
# Check detailed status
sudo systemctl status telegram-bot -l

# Check logs
sudo journalctl -u telegram-bot -n 50 --no-pager

# Test manually
cd /path/to/bot
python3 telegram_bot.py

# Check file permissions
ls -la telegram_bot.py
chmod +x telegram_bot.py
```

---

## 3. Docker Deployment

### Using Docker Compose (Recommended)

1. **Build and start**
```bash
docker-compose up -d
```

2. **View logs**
```bash
docker-compose logs -f
```

3. **Stop**
```bash
docker-compose down
```

4. **Restart**
```bash
docker-compose restart
```

5. **Update and rebuild**
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Using Docker Directly

1. **Build image**
```bash
docker build -t telegram-ai-bot .
```

2. **Run container**
```bash
docker run -d \
  --name telegram-bot \
  --restart unless-stopped \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/ai_bot.session:/app/ai_bot.session \
  --env-file .env \
  telegram-ai-bot
```

3. **View logs**
```bash
docker logs -f telegram-bot
```

4. **Stop/Start**
```bash
docker stop telegram-bot
docker start telegram-bot
```

5. **Remove container**
```bash
docker stop telegram-bot
docker rm telegram-bot
```

### Docker Management

```bash
# Execute commands in container
docker exec -it telegram-bot bash

# Copy files from container
docker cp telegram-bot:/app/user_data.json ./backup/

# Copy files to container
docker cp ./new_config.py telegram-bot:/app/

# Check resource usage
docker stats telegram-bot

# View container details
docker inspect telegram-bot
```

---

## 4. Cloud Deployment

### AWS EC2

1. **Launch EC2 Instance**
   - Choose Ubuntu 20.04 or 22.04
   - t2.micro is sufficient
   - Configure security group (only SSH needed)

2. **Connect and setup**
```bash
ssh -i your-key.pem ubuntu@your-ec2-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and pip
sudo apt install python3 python3-pip -y

# Clone/upload bot files
# Install dependencies
pip3 install -r requirements.txt

# Setup .env file
nano .env

# Use systemd or screen to run
```

3. **Keep it running**
   - Use systemd service (recommended)
   - Or use screen/tmux

### DigitalOcean Droplet

Similar to AWS EC2:

```bash
# SSH into droplet
ssh root@your-droplet-ip

# Update and install
apt update && apt upgrade -y
apt install python3 python3-pip git -y

# Upload bot files or clone from git
pip3 install -r requirements.txt

# Configure and run
```

### Heroku

1. **Create Procfile**
```
worker: python telegram_bot.py
```

2. **Create runtime.txt**
```
python-3.11.0
```

3. **Deploy**
```bash
# Login to Heroku
heroku login

# Create app
heroku create your-bot-name

# Set config vars
heroku config:set API_ID=your_id
heroku config:set API_HASH=your_hash
heroku config:set BOT_TOKEN=your_token
heroku config:set OWNER_ID=your_owner_id
heroku config:set AGENTROUTER_API_KEY=your_key

# Deploy
git push heroku main

# Scale worker
heroku ps:scale worker=1

# View logs
heroku logs --tail
```

### Railway

1. **Create railway.json**
```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "python telegram_bot.py",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

2. **Deploy via GitHub**
   - Push to GitHub
   - Connect Railway to repository
   - Add environment variables in Railway dashboard
   - Deploy automatically

### Google Cloud Run

1. **Create Dockerfile** (already included)

2. **Deploy**
```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/PROJECT_ID/telegram-bot

# Deploy to Cloud Run
gcloud run deploy telegram-bot \
  --image gcr.io/PROJECT_ID/telegram-bot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

---

## 🔒 Security Best Practices

### 1. Environment Variables

Never commit `.env` file. Use environment variables:

**Linux/macOS**
```bash
export API_ID=your_id
export API_HASH=your_hash
# etc.
```

**Windows**
```cmd
set API_ID=your_id
set API_HASH=your_hash
```

### 2. Firewall Configuration

```bash
# Allow only SSH
sudo ufw allow 22/tcp
sudo ufw enable
sudo ufw status
```

### 3. Regular Updates

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Update Python packages
pip3 install --upgrade -r requirements.txt
```

### 4. Backup Strategy

**Backup user data**
```bash
# Create backup script
cat > backup.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
cp user_data.json backups/user_data_$DATE.json
EOF

chmod +x backup.sh

# Add to crontab (run daily at 2 AM)
crontab -e
# Add: 0 2 * * * /path/to/backup.sh
```

### 5. Monitor Logs

**Set up log rotation**
```bash
sudo nano /etc/logrotate.d/telegram-bot
```

Add:
```
/var/log/telegram-bot/*.log {
    daily
    rotate 7
    compress
    delaycompress
    notifempty
    create 0640 username username
}
```

---

## 📊 Monitoring

### Simple Health Check

Create `health_check.sh`:
```bash
#!/bin/bash

if pgrep -f "telegram_bot.py" > /dev/null; then
    echo "Bot is running"
else
    echo "Bot is NOT running!"
    # Optional: restart bot
    cd /path/to/bot
    python3 telegram_bot.py &
fi
```

Add to crontab (check every 5 minutes):
```
*/5 * * * * /path/to/health_check.sh
```

### Docker Health Check

Add to docker-compose.yml:
```yaml
healthcheck:
  test: ["CMD", "python3", "-c", "import requests; requests.get('http://localhost:8080/health')"]
  interval: 30s
  timeout: 10s
  retries: 3
```

---

## 🔄 Updates and Maintenance

### Update Process

1. **Stop the bot**
```bash
sudo systemctl stop telegram-bot
# or
docker-compose down
```

2. **Backup data**
```bash
cp user_data.json user_data.json.backup
```

3. **Update code**
```bash
git pull
# or download new files
```

4. **Update dependencies**
```bash
pip3 install --upgrade -r requirements.txt
```

5. **Test changes**
```bash
python3 telegram_bot.py
# Test functionality, then Ctrl+C
```

6. **Restart bot**
```bash
sudo systemctl start telegram-bot
# or
docker-compose up -d
```

---

## 🆘 Troubleshooting

### Bot not starting

1. Check logs
2. Verify .env file
3. Test credentials
4. Check Python version (3.8+)
5. Verify all dependencies installed

### High memory usage

1. Clear conversation histories regularly
2. Limit authorized users
3. Implement conversation history limits
4. Monitor with `htop` or `docker stats`

### API errors

1. Verify API keys are valid
2. Check AgentRouter credits
3. Monitor rate limits
4. Check network connectivity

---

## 📈 Scaling

### Multiple Instances

For high traffic:

1. Use load balancer
2. Shared database for user data
3. Redis for conversation history
4. Message queue for processing

### Database Integration

Replace JSON file with PostgreSQL:

```python
import psycopg2

# Connection
conn = psycopg2.connect(
    database="telegram_bot",
    user="bot_user",
    password="secure_password",
    host="localhost"
)
```

---

## ✅ Production Checklist

- [ ] Environment variables configured
- [ ] .env file NOT in git repository
- [ ] Systemd service configured (or Docker)
- [ ] Automatic restart enabled
- [ ] Logs configured and rotating
- [ ] Backup strategy implemented
- [ ] Firewall configured
- [ ] Regular updates scheduled
- [ ] Health monitoring setup
- [ ] Error notifications configured

---

## 🎉 You're Ready!

Your bot is now production-ready! Monitor logs regularly and enjoy your AI bot!

For issues or questions, check the main README.md file.
