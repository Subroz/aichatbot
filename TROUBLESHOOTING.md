# 🔧 Troubleshooting Guide

Common issues and their solutions for the Telegram AI Bot.

## 📋 Quick Diagnostics

Run these checks first:

```bash
# 1. Check if bot is running
ps aux | grep telegram_bot.py

# 2. Check Python version (need 3.8+)
python3 --version

# 3. Check dependencies
pip3 list | grep -E "pyrogram|requests|python-dotenv"

# 4. Verify .env file exists
ls -la .env

# 5. Test bot file syntax
python3 -m py_compile telegram_bot.py
```

---

## 🚫 Bot Won't Start

### Issue: `ModuleNotFoundError: No module named 'pyrogram'`

**Solution:**
```bash
pip install --break-system-packages pyrogram tgcrypto requests python-dotenv
```

Or:
```bash
pip3 install -r requirements.txt
```

### Issue: `ValueError: Invalid API_ID`

**Problem:** Missing or incorrect API credentials in `.env`

**Solution:**
1. Check `.env` file exists:
   ```bash
   cat .env
   ```

2. Verify format:
   ```env
   API_ID=12345678
   API_HASH=abc123def456...
   BOT_TOKEN=123456789:ABC...
   OWNER_ID=987654321
   ```

3. Get credentials:
   - API_ID & API_HASH: https://my.telegram.org
   - BOT_TOKEN: @BotFather on Telegram
   - OWNER_ID: @userinfobot on Telegram

### Issue: Bot starts but immediately crashes

**Check logs:**
```bash
python3 telegram_bot.py 2>&1 | tee bot.log
```

**Common causes:**
1. Invalid bot token → Get new token from @BotFather
2. Invalid API credentials → Verify at my.telegram.org
3. Port conflict → No ports needed for bot
4. Missing permissions → Check file permissions

---

## 🤐 Bot Not Responding

### Issue: Bot doesn't reply to messages

**Diagnostic steps:**

1. **Check authorization:**
   ```
   Send: /status
   Expected: "✅ Authorized" or "👑 Owner"
   ```

2. **Verify bot is in chat:**
   - Private chat: Should work if authorized
   - Group: Check if bot is member

3. **Check logs:**
   ```bash
   # If using systemd
   sudo journalctl -u telegram-bot -n 50
   
   # If running manually
   Check terminal output
   ```

### Issue: "🚫 Not Authorized" message

**Solution:**

For users:
```
1. Send: /request
2. Wait for owner approval
```

For owner:
```
1. Check if OWNER_ID in .env matches your user ID
2. Get your ID from @userinfobot
3. Update .env and restart bot
```

For groups:
```
1. Owner must be in group
2. Owner sends: /authgroup
3. Now members can use bot
```

---

## 🔌 API Connection Issues

### Issue: "❌ API Error: 401"

**Problem:** Invalid AgentRouter API key

**Solution:**
1. Get new key: https://agentrouter.org/console/token
2. Update in `.env`:
   ```env
   AGENTROUTER_API_KEY=sk-your-new-key-here
   ```
3. Restart bot

### Issue: "⏱️ Request timed out"

**Problem:** Network issues or API overload

**Solutions:**

1. **Check network:**
   ```bash
   ping agentrouter.org
   curl https://agentrouter.org
   ```

2. **Increase timeout** in `telegram_bot.py`:
   ```python
   response = requests.post(
       self.base_url,
       headers=self.headers,
       json=payload,
       timeout=120  # Increase from 60
   )
   ```

3. **Check API status:**
   - Visit https://agentrouter.org
   - Check if service is up

### Issue: "❌ API Error: 429"

**Problem:** Rate limit exceeded

**Solutions:**
1. Reduce usage (use /clear more often)
2. Limit authorized users
3. Wait a few minutes
4. Check AgentRouter quota

### Issue: "❌ API Error: 500"

**Problem:** Server-side error

**Solution:**
1. Wait a few minutes and retry
2. Check AgentRouter status page
3. Use /clear to reduce context size
4. Try again with shorter message

---

## 💬 Conversation Issues

### Issue: Bot gives irrelevant responses

**Problem:** Too much conversation history

**Solution:**
```
Send: /clear
Then: Start new conversation
```

### Issue: Bot forgets context quickly

**Problem:** History limit too low

**Solution:** Edit `telegram_bot.py`:
```python
# Find this line:
if len(user_conversations[user_id]) > 20:

# Change to higher number:
if len(user_conversations[user_id]) > 40:
```

**Note:** Higher = more context but higher API costs

### Issue: Conversations mixing between users

**This should never happen!** Each user has isolated history.

**If it does:**
1. Restart bot
2. Check for code modifications
3. Use /clear for affected users

---

## 🔍 Inline Mode Issues

### Issue: Inline mode not working

**Solution:**

1. **Enable inline mode in BotFather:**
   ```
   1. Open @BotFather
   2. Send: /setinline
   3. Select your bot
   4. Enter placeholder (e.g., "Ask me...")
   ```

2. **Test inline mode:**
   ```
   In any chat type: @yourbotusername test
   ```

3. **Check bot username:**
   - Make sure you're using correct username
   - Username should not have spaces

### Issue: Inline results not showing

**Diagnostic:**
```python
# Add debug logging in telegram_bot.py
@app.on_inline_query()
async def handle_inline_query(client, inline_query: InlineQuery):
    print(f"Inline query: {inline_query.query}")  # Add this
    # ... rest of code
```

**Common causes:**
1. Query too short → Type more characters
2. API timeout → Check network
3. Bot not started → Verify bot is running

---

## 👥 Group Chat Issues

### Issue: Bot not responding in group

**Solutions:**

1. **Check group authorization:**
   ```
   Owner in group: /authgroup
   ```

2. **Reply to bot message:**
   - Bot only responds to replies
   - Not to all messages

3. **Check bot permissions:**
   - Bot must be able to read messages
   - Check group settings

### Issue: "/authgroup command not working"

**Problem:** Not owner or not in group

**Solution:**
1. Verify you're the owner (check OWNER_ID)
2. Make sure you're in the group
3. Send command in the group (not private)

---

## 💾 Data & Storage Issues

### Issue: `user_data.json` not updating

**Check permissions:**
```bash
ls -la user_data.json
chmod 644 user_data.json
```

**Verify write access:**
```bash
touch user_data.json
```

### Issue: Lost all authorized users

**Recovery:**

If you have backup:
```bash
cp user_data.json.backup user_data.json
systemctl restart telegram-bot
```

If no backup:
```bash
# Recreate user_data.json
echo '{"users": [YOUR_OWNER_ID], "groups": []}' > user_data.json
```

Then re-authorize users with `/auth <user_id>`

---

## 🐳 Docker Issues

### Issue: Container won't start

**Check logs:**
```bash
docker logs telegram-bot
```

**Common fixes:**

1. **Rebuild container:**
   ```bash
   docker-compose down
   docker-compose build --no-cache
   docker-compose up -d
   ```

2. **Check .env file:**
   ```bash
   cat .env
   # Make sure it's in same directory as docker-compose.yml
   ```

3. **Verify mounts:**
   ```bash
   docker-compose config
   # Check if volumes are correct
   ```

### Issue: Container running but bot not responding

**Access container:**
```bash
docker exec -it telegram-bot bash
python3 telegram_bot.py
# Check for errors
```

### Issue: Permission denied on volumes

**Fix permissions:**
```bash
sudo chown -R $USER:$USER ./data
chmod -R 755 ./data
```

---

## 🔐 Authentication Issues

### Issue: Owner commands not working

**Problem:** OWNER_ID mismatch

**Solution:**

1. **Get your actual user ID:**
   - Message @userinfobot on Telegram
   - Copy the number

2. **Update .env:**
   ```env
   OWNER_ID=987654321  # Your actual ID
   ```

3. **Restart bot**

### Issue: Access requests not reaching owner

**Diagnostic:**

1. **Check owner ID:**
   ```bash
   grep OWNER_ID .env
   ```

2. **Test owner messaging:**
   - Have a friend send /request
   - Check if you receive notification
   - Check bot logs for errors

**Fix:**
```python
# In telegram_bot.py, find this line:
await client.send_message(OWNER_ID, request_text)

# Add error handling:
try:
    await client.send_message(OWNER_ID, request_text)
    print(f"Sent request notification to {OWNER_ID}")
except Exception as e:
    print(f"Error sending to owner: {e}")
```

---

## 🔄 Update/Restart Issues

### Issue: Changes not taking effect

**Solution:**

1. **Properly restart:**
   ```bash
   # Systemd
   sudo systemctl restart telegram-bot
   
   # Docker
   docker-compose restart
   
   # Manual
   # Ctrl+C to stop, then:
   python3 telegram_bot.py
   ```

2. **Clear Python cache:**
   ```bash
   find . -type d -name __pycache__ -exec rm -r {} +
   find . -type f -name "*.pyc" -delete
   ```

### Issue: Old session conflicts

**Solution:**
```bash
# Remove session file
rm ai_bot.session
rm ai_bot.session-journal

# Restart bot (will create new session)
python3 telegram_bot.py
```

---

## 📊 Performance Issues

### Issue: Bot running slow

**Diagnostics:**

1. **Check memory:**
   ```bash
   # Regular
   free -h
   
   # Docker
   docker stats telegram-bot
   ```

2. **Check CPU:**
   ```bash
   top -p $(pgrep -f telegram_bot.py)
   ```

**Solutions:**

1. **Limit conversation history:**
   ```python
   # Reduce from 20 to 10
   if len(user_conversations[user_id]) > 10:
   ```

2. **Restart regularly:**
   ```bash
   # Add to crontab (restart daily at 3 AM)
   0 3 * * * systemctl restart telegram-bot
   ```

3. **Monitor authorized users:**
   ```
   Send: /stats
   If too many users → Consider limits
   ```

---

## 🌐 Network Issues

### Issue: Connection errors

**Check connectivity:**
```bash
# Test Telegram API
curl https://api.telegram.org

# Test AgentRouter
curl https://agentrouter.org

# Check DNS
nslookup api.telegram.org
```

**Firewall:**
```bash
# Allow outbound HTTPS
sudo ufw allow out 443/tcp
sudo ufw allow out 80/tcp
```

---

## 📝 Logging & Debugging

### Enable detailed logging

Edit `telegram_bot.py`:
```python
# Change logging level
logging.basicConfig(
    level=logging.DEBUG,  # Changed from INFO
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Save logs to file

```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("bot.log"),
        logging.StreamHandler()
    ]
)
```

### View logs

```bash
# Systemd
sudo journalctl -u telegram-bot -f

# Docker
docker logs -f telegram-bot

# File
tail -f bot.log
```

---

## 🆘 Emergency Recovery

### Bot completely broken?

1. **Stop everything:**
   ```bash
   sudo systemctl stop telegram-bot
   # or
   docker-compose down
   # or
   pkill -f telegram_bot.py
   ```

2. **Backup data:**
   ```bash
   cp user_data.json user_data.json.backup
   cp .env .env.backup
   ```

3. **Fresh start:**
   ```bash
   # Reinstall dependencies
   pip3 install --force-reinstall -r requirements.txt
   
   # Remove session
   rm *.session*
   
   # Test manually
   python3 telegram_bot.py
   ```

4. **If still broken, restore:**
   ```bash
   # Download fresh copy
   # Restore backups:
   cp user_data.json.backup user_data.json
   cp .env.backup .env
   ```

---

## 📞 Getting More Help

### Before asking for help, collect:

1. **Error messages:**
   ```bash
   python3 telegram_bot.py 2>&1 | tee error.log
   ```

2. **System info:**
   ```bash
   python3 --version
   pip3 list
   uname -a
   ```

3. **Configuration** (sanitized):
   ```bash
   cat .env | sed 's/=.*$/=XXX/'
   ```

### Where to get help:

- Check this guide thoroughly
- Review README.md
- Check DEPLOYMENT.md
- Review bot logs
- Check AgentRouter documentation

---

## ✅ Prevention Checklist

- [ ] Regular backups of user_data.json
- [ ] Monitor /stats weekly
- [ ] Check logs for errors
- [ ] Update dependencies monthly
- [ ] Test after updates
- [ ] Keep .env file secure
- [ ] Document any customizations
- [ ] Monitor API usage
- [ ] Test disaster recovery plan

---

## 💡 Pro Troubleshooting Tips

1. **Always check logs first**
2. **Test in isolation** (stop, test manually, restart)
3. **One change at a time**
4. **Keep backups**
5. **Document solutions**
6. **Monitor regularly**
7. **Update cautiously**
8. **Test before deploying**

---

**Still stuck? Start with the basics:**
1. Is bot running? (`ps aux | grep telegram`)
2. Are credentials correct? (check .env)
3. What do logs say? (`journalctl -u telegram-bot`)
4. Can you reproduce? (test manually)
5. Did you recently change something? (revert)

Good luck! 🍀
