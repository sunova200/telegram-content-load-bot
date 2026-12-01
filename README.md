<h1 align="center">
  Save Restricted Content Bot
</h1>

A Telegram bot to save restricted content from channels and groups, with features like custom thumbnails, batch extraction, and support for large file uploads.

## Features
- Extract content from both public and private channels/groups.
- Custom bot functionality via `/setbot`.
- 128-bit encryption for session data.
- Rename and forward content to other channels or users.
- Extract restricted content from other bots.
- `/login` method along with session-based login.
- Custom captions and thumbnails.
- Delete or replace words in filenames and captions.
- Download videos/audio from YouTube, Instagram, and 100+ sites.
- Supports 4GB file uploads with premium string sessions.
- File splitter for non-premium accounts.
- Directly upload to topics in topic-enabled groups.
- Real-time download and upload progress.

## Commands
- `/start` - Start the bot
- `/batch` - Extract content in bulk
- `/single` - Process a single link
- `/login` - Login to your Telegram account
- `/logout` - Logout from the bot
- `/setbot` - Add your custom bot
- `/rembot` - Remove your custom bot
- `/dl` - Download videos from 30+ sites
- `/adl` - Download audio from 30+ sites
- `/settings` - Personalize settings
- `/help` - How to use guide
- `/commands` - View all commands
- `/id` - View user ID, chat ID
- `/status` - Check your plan details
- `/plan` - Check premium plans
- `/cancel` - Cancel ongoing process

## Required Variables
- `API_ID` - Your API ID from https://my.telegram.org
- `API_HASH` - Your API Hash from https://my.telegram.org
- `BOT_TOKEN` - Bot token from @BotFather
- `OWNER_ID` - User ID(s) of bot owner(s)
- `MONGO_DB` - MongoDB connection URL
- `LOG_GROUP` - Log channel/group ID
- `FORCE_SUB` - Channel ID for forced subscription
- `FREEMIUM_LIMIT` - Default limit: 50
- `PREMIUM_LIMIT` - Default limit: 500
- `STRING` - Optional premium session string
- `YT_COOKIES` - YouTube cookies
- `INSTA_COOKIES` - Instagram cookies

## Deployment

### VPS
```bash
sudo apt update && sudo apt install ffmpeg git python3-pip
git clone your_repo_link
cd your_repo_name
pip3 install -r requirements.txt
python3 main.py
```

### Heroku
1. Fork the repo
2. Click Deploy
3. Enter required variables and deploy

### Docker
```bash
docker build -t save-bot .
docker run -e API_ID=your_id -e API_HASH=your_hash -e BOT_TOKEN=your_token save-bot
```

## License
This project is licensed under the GNU General Public License v3.0.
