# Deployment Guide - Save Restricted Content Bot

This guide explains how to safely deploy your bot to Railway, Render, or Heroku with environment variables.

---

## Prerequisites

1. **Telegram Bot Token**: Get from [@BotFather](https://t.me/botfather)
2. **API Credentials**: Get from [my.telegram.org/apps](https://my.telegram.org/apps)
3. **MongoDB Database**: Free tier available at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
4. **Logging Channel**: Create a Telegram channel for error logs

---

## Local Development Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Create `.env` File
Copy `.env.example` to `.env` and fill in your credentials:
```bash
cp .env.example .env
```

Edit `.env` with your actual credentials:
```
BOT_TOKEN=your_actual_bot_token
API_ID=your_actual_api_id
API_HASH=your_actual_api_hash
ADMINS=123456789,987654321
DB_URI=mongodb+srv://user:pass@cluster.mongodb.net/
DB_NAME=SaveRestricted2
LOG_CHANNEL=-1001234567890
```

### 3. Run Locally
```bash
python bot.py
```

> ⚠️ **IMPORTANT**: Never commit `.env` to git. It's already in `.gitignore`.

---

## Deployment on Railway

### 1. Create Railway Account
- Go to [railway.app](https://railway.app)
- Sign in with GitHub

### 2. Create New Project
- Click "New Project"
- Select "Deploy from GitHub"
- Select your repository

### 3. Set Environment Variables
- Go to **Variables** tab
- Add each variable from `.env.example`:
  - `BOT_TOKEN`
  - `API_ID`
  - `API_HASH`
  - `ADMINS`
  - `DB_URI`
  - `DB_NAME`
  - `LOG_CHANNEL`

### 4. Deploy
- Railway auto-deploys on git push
- Or manually trigger deployment

### 5. View Logs
```bash
railway logs
```

---

## Deployment on Render

### 1. Create Render Account
- Go to [render.com](https://render.com)
- Sign up with GitHub

### 2. Create New Service
- Click "New +"
- Select "Web Service"
- Connect your GitHub repository

### 3. Configure Service
- **Name**: `save-restricted-bot`
- **Environment**: `Python 3`
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python bot.py`

### 4. Set Environment Variables
- Go to **Environment** tab
- Add all variables from `.env.example`

### 5. Deploy
- Click "Deploy"
- Check logs under **Logs** tab

---

## Deployment on Heroku

### 1. Create Heroku Account
- Go to [heroku.com](https://heroku.com)
- Sign up

### 2. Install Heroku CLI
```bash
# Windows
choco install heroku-cli

# macOS
brew tap heroku/brew && brew install heroku

# Linux
curl https://cli-assets.heroku.com/install.sh | sh
```

### 3. Login to Heroku
```bash
heroku login
```

### 4. Create Heroku App
```bash
heroku create your-bot-name
```

### 5. Add Environment Variables
```bash
heroku config:set BOT_TOKEN=your_token
heroku config:set API_ID=your_api_id
heroku config:set API_HASH=your_api_hash
heroku config:set ADMINS=123456789,987654321
heroku config:set DB_URI=your_mongodb_uri
heroku config:set DB_NAME=SaveRestricted2
heroku config:set LOG_CHANNEL=-1001234567890
```

### 6. Deploy
```bash
git push heroku main
```

Or if your main branch is `master`:
```bash
git push heroku master
```

### 7. View Logs
```bash
heroku logs -t
```

### 8. Keep Bot Alive (Optional)
Heroku puts free apps to sleep. The `keep_alive.py` file helps prevent this.

---

## Environment Variables Reference

| Variable | Description | Example |
|----------|-------------|---------|
| `BOT_TOKEN` | Telegram bot token from @BotFather | `123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11` |
| `API_ID` | App ID from my.telegram.org | `1234567` |
| `API_HASH` | App Hash from my.telegram.org | `abcd1234efgh5678ijkl9012mnop3456` |
| `ADMINS` | Comma-separated admin user IDs | `123456789,987654321` |
| `DB_URI` | MongoDB connection string | `mongodb+srv://user:pass@cluster.mongodb.net/` |
| `DB_NAME` | Database name | `SaveRestricted2` |
| `LOG_CHANNEL` | Telegram channel ID for logs | `-1001234567890` |

---

## Security Best Practices

✅ **DO:**
- Use `.env.example` as a template (no credentials)
- Keep `.env` in `.gitignore` (already configured)
- Use strong, unique passwords for MongoDB
- Enable IP whitelisting on MongoDB Atlas
- Rotate bot token if compromised
- Use separate test and production bots

❌ **DON'T:**
- Commit `.env` file to git
- Share credentials in messages or emails
- Use weak passwords
- Commit bot tokens in code
- Use production credentials in test environments

---

## Troubleshooting

### Bot not responding
1. Check bot token in environment variables
2. View deployment logs
3. Verify API credentials are correct

### Database connection failed
1. Check `DB_URI` is correct
2. Verify IP whitelist on MongoDB Atlas includes deployment server
3. Check `DB_NAME` exists

### Environment variables not loading
- For local development: Ensure `.env` file exists
- For cloud: Verify all variables are set in platform's environment section
- Restart bot/service after adding variables

---

## Support

For issues:
1. Check deployment platform's logs
2. Verify all environment variables are set
3. Ensure MongoDB connection is working
4. Test locally before deploying
