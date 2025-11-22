# 🤖 Telegram AI Bot with AgentRouter

A feature-rich Telegram bot powered by Claude AI via AgentRouter API, built with Pyrogram.

## ✨ Features

### 🎯 Core Features
- **AI Chat**: Powered by Claude Sonnet 4 via AgentRouter API
- **Inline Mode**: Use the bot in any chat with `@botusername query`
- **Group Support**: Works in group chats with reply-to-bot functionality
- **User Authentication**: Control who can use your bot
- **Owner Commands**: Full administrative control
- **Conversation History**: Maintains context across messages
- **Beautiful UI**: Interactive buttons and formatted responses

### 🔐 Security Features
- User authorization system
- Group authorization system
- Owner-only administrative commands
- Access request system
- Persistent storage of authorized users

### 💬 Chat Features
- Context-aware conversations
- Conversation history management
- Clear history command
- Typing indicators
- Markdown formatting support

### 👑 Admin Features
- Authorize/unauthorize users
- Authorize/unauthorize groups
- List authorized users and groups
- Broadcast messages to all users
- Bot statistics
- Access request notifications

## 📋 Requirements

- Python 3.8+
- Telegram Bot Token (from [@BotFather](https://t.me/BotFather))
- Telegram API credentials (from [my.telegram.org](https://my.telegram.org))
- AgentRouter API Key (from [agentrouter.org](https://agentrouter.org/console/token))

## 🚀 Quick Start

### 1. Clone or Download

Download the bot files to your server.

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Get Your Credentials

#### Telegram Bot Token
1. Open Telegram and search for [@BotFather](https://t.me/BotFather)
2. Send `/newbot` and follow instructions
3. Copy your bot token

#### Telegram API Credentials
1. Go to [my.telegram.org](https://my.telegram.org)
2. Log in with your phone number
3. Click "API Development Tools"
4. Create an app and copy `api_id` and `api_hash`

#### Your User ID
1. Open [@userinfobot](https://t.me/userinfobot) on Telegram
2. Start the bot to get your user ID

#### AgentRouter API Key
1. Visit [agentrouter.org/console/token](https://agentrouter.org/console/token)
2. Sign up/login and generate an API key
3. Copy your API key (starts with `sk-`)

### 4. Configure Environment

Create a `.env` file:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# Telegram Bot Configuration
API_ID=12345678
API_HASH=abcdef1234567890abcdef1234567890
BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz

# Owner Configuration (Your Telegram User ID)
OWNER_ID=987654321

# AgentRouter API Configuration
AGENTROUTER_API_KEY=sk-your-api-key-here
AGENTROUTER_BASE_URL=https://agentrouter.org/
```

### 5. Run the Bot

```bash
python telegram_bot.py
```

The bot will start and you'll see:
```
🚀 Starting bot...
👑 Owner ID: 987654321
👤 Authorized Users: 1
👥 Authorized Groups: 0
```

## 📱 Usage

### User Commands

| Command | Description |
|---------|-------------|
| `/start` | Start the bot and see welcome message |
| `/chat` | Start chatting with AI |
| `/clear` | Clear your conversation history |
| `/help` | Show all available commands |
| `/request` | Request bot access |
| `/status` | Check your authorization status |

### Owner Commands

| Command | Description |
|---------|-------------|
| `/auth <user_id>` | Authorize a user |
| `/unauth <user_id>` | Unauthorize a user |
| `/authgroup` | Authorize current group |
| `/unauthgroup` | Unauthorize current group |
| `/listusers` | List all authorized users |
| `/listgroups` | List all authorized groups |
| `/broadcast <message>` | Send message to all authorized users |
| `/stats` | Show bot statistics |

### 💬 Regular Chat

Just send any message to the bot (if authorized):

```
You: What is Python?

Bot: Python is a high-level, interpreted programming language...
```

### 🔍 Inline Mode

Use the bot in any chat without adding it:

```
@yourbotusername What is the weather like?
```

The bot will show results that you can send to the chat.

### 👥 Group Usage

1. Add the bot to your group
2. Owner must authorize the group: `/authgroup`
3. Reply to the bot's messages to interact with it

## 🎨 Features Overview

### Authentication System

The bot has a three-tier authorization system:

1. **Owner**: Full access to all features (set via OWNER_ID)
2. **Authorized Users**: Can use AI chat and all user commands
3. **Unauthorized Users**: Can only use `/start`, `/help`, and `/request`

### Access Request Flow

1. User sends `/request`
2. Owner receives notification with user details
3. Owner can approve with `/auth <user_id>`
4. User receives confirmation message

### Conversation Management

- Each user has their own conversation history
- History is maintained across messages for context
- Use `/clear` to reset and start fresh
- History is limited to last 20 messages to manage API costs

### Inline Mode

Perfect for quick queries:
- Type `@botusername` followed by your question
- Get instant AI responses
- Share responses in any chat
- Works in groups, channels, and private chats

## 🔧 Advanced Configuration

### Customizing AI Responses

Edit the `AgentRouterAI` class in `telegram_bot.py`:

```python
def chat(self, messages: List[Dict], max_tokens: int = 2000):
    payload = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": max_tokens,  # Adjust for longer/shorter responses
        "messages": messages
    }
```

### Conversation History Length

Change the history limit in `handle_message` function:

```python
# Limit conversation history to last 20 messages
if len(user_conversations[user_id]) > 20:  # Change this number
    user_conversations[user_id] = user_conversations[user_id][-20:]
```

### Custom Welcome Message

Edit the `start_command` function to customize the welcome message.

## 📊 Data Storage

The bot stores authorization data in `user_data.json`:

```json
{
  "users": [123456789, 987654321],
  "groups": [-1001234567890]
}
```

**Note**: In production, consider using a proper database like PostgreSQL or MongoDB.

## 🐛 Troubleshooting

### Bot doesn't respond
- Check if API keys are correct in `.env`
- Verify the bot is running without errors
- Check if user/group is authorized

### "API Error" messages
- Verify AGENTROUTER_API_KEY is valid
- Check if you have credits on AgentRouter
- Ensure AGENTROUTER_BASE_URL is correct

### Inline mode not working
- Go to [@BotFather](https://t.me/BotFather)
- Send `/setinline`
- Select your bot
- Set a placeholder text

### Import errors
```bash
pip install --break-system-packages pyrogram tgcrypto requests python-dotenv
```

## 🔒 Security Best Practices

1. **Never share your `.env` file**
2. **Keep your bot token secret**
3. **Regularly update dependencies**
4. **Monitor authorized users**
5. **Use strong API keys**
6. **Backup user_data.json regularly**

## 📝 API Costs

AgentRouter provides free credits, but monitor your usage:
- Each message uses tokens based on length
- Conversation history increases token usage
- Use `/clear` to reduce context size
- Consider limiting authorized users

## 🎯 Production Deployment

### Using systemd (Linux)

Create `/etc/systemd/system/telegram-bot.service`:

```ini
[Unit]
Description=Telegram AI Bot
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/bot
ExecStart=/usr/bin/python3 telegram_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
sudo systemctl status telegram-bot
```

### Using Docker

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY telegram_bot.py .
COPY .env .

CMD ["python", "telegram_bot.py"]
```

Build and run:
```bash
docker build -t telegram-bot .
docker run -d --name telegram-bot --restart unless-stopped telegram-bot
```

## 🤝 Contributing

Feel free to:
- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## 📄 License

This project is open source and available for personal and commercial use.

## 🙏 Credits

- **Pyrogram**: Amazing Telegram MTProto library
- **AgentRouter**: AI API proxy service
- **Anthropic**: Claude AI models

## 💡 Tips

1. **Start small**: Test with yourself first before authorizing others
2. **Monitor usage**: Keep track of API costs
3. **Be responsive**: Reply to access requests promptly
4. **Regular backups**: Save `user_data.json` regularly
5. **Update regularly**: Keep dependencies updated

## 📞 Support

If you encounter issues:
1. Check this README thoroughly
2. Verify all credentials are correct
3. Check bot logs for errors
4. Ensure Python and dependencies are up to date

## 🎉 Enjoy!

Your cool AI-powered Telegram bot is ready to go! Have fun chatting with Claude via Telegram! 🚀

---

Made with ❤️ using Pyrogram and Claude AI
