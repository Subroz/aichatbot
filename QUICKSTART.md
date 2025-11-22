# 🚀 Quick Start Guide

Get your Telegram AI bot running in 5 minutes!

## Step 1: Get Bot Token from BotFather

1. Open Telegram and search for `@BotFather`
2. Send `/newbot`
3. Choose a name for your bot (e.g., "My Cool AI Bot")
4. Choose a username (e.g., "my_cool_ai_bot")
5. **Copy the bot token** (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Enable Inline Mode
1. While still in BotFather, send `/setinline`
2. Select your bot
3. Enter a placeholder text (e.g., "Ask me anything...")

## Step 2: Get Telegram API Credentials

1. Go to https://my.telegram.org
2. Log in with your phone number
3. Click "API Development Tools"
4. Fill in the form:
   - App title: "My Telegram Bot"
   - Short name: "mybot"
   - Platform: Other
5. **Copy api_id and api_hash**

## Step 3: Get Your User ID

1. Open `@userinfobot` on Telegram
2. Start the bot
3. **Copy your user ID** (a number like `987654321`)

## Step 4: Get AgentRouter API Key

1. Visit https://agentrouter.org/console/token
2. Sign up or log in
3. Generate a new API key
4. **Copy the API key** (starts with `sk-`)

## Step 5: Install Dependencies

```bash
pip install pyrogram tgcrypto requests python-dotenv
```

## Step 6: Configure the Bot

Create a `.env` file in the same folder as `telegram_bot.py`:

```env
API_ID=your_api_id_here
API_HASH=your_api_hash_here
BOT_TOKEN=your_bot_token_here
OWNER_ID=your_telegram_user_id
AGENTROUTER_API_KEY=sk-your-api-key-here
AGENTROUTER_BASE_URL=https://agentrouter.org/
```

**Replace:**
- `your_api_id_here` with your api_id from Step 2
- `your_api_hash_here` with your api_hash from Step 2  
- `your_bot_token_here` with your bot token from Step 1
- `your_telegram_user_id` with your user ID from Step 3
- `sk-your-api-key-here` with your AgentRouter key from Step 4

## Step 7: Run the Bot

```bash
python telegram_bot.py
```

You should see:
```
🚀 Starting bot...
👑 Owner ID: 987654321
👤 Authorized Users: 1
👥 Authorized Groups: 0
```

## Step 8: Test Your Bot

1. Open Telegram and search for your bot username
2. Send `/start`
3. Try chatting with it!

## 🎯 Quick Commands

- `/start` - Start the bot
- `/chat` - Start AI conversation  
- `/clear` - Clear conversation history
- `/help` - Show all commands

## 🔍 Try Inline Mode

In any chat, type:
```
@yourbotusername What is Python?
```

## 👥 Add to Group (Optional)

1. Add bot to your group
2. As owner, send `/authgroup` in the group
3. Members can now reply to bot messages

## ⚠️ Troubleshooting

**Bot not responding?**
- Check all credentials in `.env` are correct
- Make sure the bot is running (check terminal)
- Verify you're the owner (OWNER_ID matches your ID)

**API errors?**
- Check AgentRouter API key is valid
- Ensure you have credits on AgentRouter

**Can't find bot?**
- Make sure bot username is correct
- Check if bot is running

## 🎉 Success!

Your bot is now running! You can:
- Chat with AI in private messages
- Use inline mode anywhere
- Add it to groups
- Authorize other users with `/auth <user_id>`

## 📚 Next Steps

- Read the full `README.md` for advanced features
- Authorize friends: `/auth <their_user_id>`
- Check stats: `/stats`
- Broadcast messages: `/broadcast Hello everyone!`

---

Need help? Check the full README.md file!
