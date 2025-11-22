"""
Cool Telegram Bot with AgentRouter AI Integration
Features:
- Inline mode support
- User authentication
- Group chat support
- Owner-only commands
- AI chat using AgentRouter API
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional

try:
    from pyrogram import Client, filters
    from pyrogram.types import (
        Message, 
        InlineQuery, 
        InlineQueryResultArticle,
        InputTextMessageContent,
        InlineKeyboardMarkup,
        InlineKeyboardButton,
        CallbackQuery
    )
    from pyrogram.enums import ParseMode, ChatType
except ImportError:
    print("Installing pyrogram...")
    os.system("pip install --break-system-packages pyrogram tgcrypto")
    from pyrogram import Client, filters
    from pyrogram.types import (
        Message, 
        InlineQuery, 
        InlineQueryResultArticle,
        InputTextMessageContent,
        InlineKeyboardMarkup,
        InlineKeyboardButton,
        CallbackQuery
    )
    from pyrogram.enums import ParseMode, ChatType

import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
API_ID = os.getenv("API_ID")
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))
AGENTROUTER_API_KEY = os.getenv("AGENTROUTER_API_KEY", "")
AGENTROUTER_BASE_URL = os.getenv("AGENTROUTER_BASE_URL", "https://agentrouter.org/")

# Data storage (in production, use a database)
USER_DATA_FILE = "user_data.json"
authorized_users = set()
authorized_groups = set()
user_conversations: Dict[int, List[Dict]] = {}

# Initialize Pyrogram client
app = Client(
    "ai_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# Load user data
def load_user_data():
    """Load authorized users and groups from file"""
    global authorized_users, authorized_groups
    try:
        if os.path.exists(USER_DATA_FILE):
            with open(USER_DATA_FILE, 'r') as f:
                data = json.load(f)
                authorized_users = set(data.get('users', []))
                authorized_groups = set(data.get('groups', []))
                logger.info(f"Loaded {len(authorized_users)} users and {len(authorized_groups)} groups")
    except Exception as e:
        logger.error(f"Error loading user data: {e}")

def save_user_data():
    """Save authorized users and groups to file"""
    try:
        with open(USER_DATA_FILE, 'w') as f:
            json.dump({
                'users': list(authorized_users),
                'groups': list(authorized_groups)
            }, f, indent=2)
    except Exception as e:
        logger.error(f"Error saving user data: {e}")

# AgentRouter API Integration
class AgentRouterAI:
    """AgentRouter API client for AI chat"""
    
    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url.rstrip('/') + '/v1/messages'
        self.headers = {
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01"
        }
    
    def chat(self, messages: List[Dict], max_tokens: int = 2000) -> Optional[str]:
        """Send chat request to AgentRouter API"""
        try:
            payload = {
                "model": "claude-sonnet-4-20250514",
                "max_tokens": max_tokens,
                "messages": messages
            }
            
            response = requests.post(
                self.base_url,
                headers=self.headers,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                return data['content'][0]['text']
            else:
                logger.error(f"API Error: {response.status_code} - {response.text}")
                return f"❌ API Error: {response.status_code}"
                
        except requests.exceptions.Timeout:
            return "⏱️ Request timed out. Please try again."
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return f"❌ Error: {str(e)}"

# Initialize AI client
ai_client = AgentRouterAI(AGENTROUTER_API_KEY, AGENTROUTER_BASE_URL)

# Authorization decorators
def owner_only(func):
    """Decorator to restrict commands to owner only"""
    async def wrapper(client, message: Message):
        if message.from_user.id != OWNER_ID:
            await message.reply("🚫 This command is only available to the bot owner.")
            return
        return await func(client, message)
    return wrapper

def authorized_only(func):
    """Decorator to check if user/group is authorized"""
    async def wrapper(client, message: Message):
        user_id = message.from_user.id
        chat_id = message.chat.id
        
        # Owner is always authorized
        if user_id == OWNER_ID:
            return await func(client, message)
        
        # Check authorization based on chat type
        if message.chat.type in [ChatType.GROUP, ChatType.SUPERGROUP]:
            if chat_id not in authorized_groups:
                await message.reply("🚫 This group is not authorized. Contact the bot owner.")
                return
        else:
            if user_id not in authorized_users:
                await message.reply("🚫 You are not authorized. Use /request to request access.")
                return
        
        return await func(client, message)
    return wrapper

# Commands
@app.on_message(filters.command("start") & filters.private)
async def start_command(client, message: Message):
    """Welcome message"""
    user_name = message.from_user.first_name
    welcome_text = f"""
👋 **Welcome {user_name}!**

I'm an AI-powered bot using AgentRouter's Claude API!

**🎯 Features:**
• 🤖 AI Chat powered by Claude Sonnet 4
• 🔍 Inline mode for quick queries
• 👥 Group chat support
• 🔐 User authentication system

**📝 Commands:**
/chat - Start a conversation with AI
/clear - Clear your conversation history
/help - Show all commands
/request - Request bot access

**💡 Inline Mode:**
Type `@{(await client.get_me()).username} your question` in any chat!

Ready to chat? Just send me a message! 🚀
"""
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("💬 Start Chat", callback_data="start_chat")],
        [InlineKeyboardButton("📚 Help", callback_data="show_help")]
    ])
    
    await message.reply(welcome_text, reply_markup=keyboard)

@app.on_message(filters.command("help"))
async def help_command(client, message: Message):
    """Show help information"""
    help_text = """
📚 **Bot Commands:**

**👤 User Commands:**
/start - Start the bot
/chat - Chat with AI
/clear - Clear conversation history
/request - Request bot access
/status - Check your auth status

**👑 Owner Commands:**
/auth - Authorize a user
/unauth - Unauthorize a user
/authgroup - Authorize current group
/unauthgroup - Unauthorize current group
/listusers - List authorized users
/listgroups - List authorized groups
/broadcast - Send message to all users
/stats - Bot statistics

**🔍 Inline Mode:**
Use `@botusername <query>` in any chat to get AI responses!

**💬 Chat Tips:**
• Just send any message to chat with AI
• Use /clear to start fresh
• AI remembers context in your conversation
"""
    await message.reply(help_text)

@app.on_message(filters.command("chat"))
@authorized_only
async def chat_command(client, message: Message):
    """Start chat with instructions"""
    await message.reply(
        "💬 **AI Chat Mode Activated!**\n\n"
        "Just send me any message and I'll respond using AI.\n"
        "Use /clear to reset the conversation."
    )

@app.on_message(filters.command("clear"))
@authorized_only
async def clear_command(client, message: Message):
    """Clear user's conversation history"""
    user_id = message.from_user.id
    if user_id in user_conversations:
        del user_conversations[user_id]
    await message.reply("🗑️ Your conversation history has been cleared!")

@app.on_message(filters.command("request"))
async def request_command(client, message: Message):
    """Request bot access"""
    user = message.from_user
    user_id = user.id
    
    if user_id == OWNER_ID:
        await message.reply("👑 You're the owner! You have full access.")
        return
    
    if user_id in authorized_users:
        await message.reply("✅ You're already authorized!")
        return
    
    # Notify owner
    request_text = f"""
🔔 **Access Request**

**User:** {user.first_name} {user.last_name or ''}
**Username:** @{user.username or 'N/A'}
**User ID:** `{user_id}`

Use `/auth {user_id}` to authorize this user.
"""
    
    try:
        await client.send_message(OWNER_ID, request_text)
        await message.reply(
            "✉️ Your request has been sent to the bot owner.\n"
            "You'll be notified once approved!"
        )
    except Exception as e:
        logger.error(f"Error sending request: {e}")
        await message.reply("❌ Error sending request. Please try again later.")

@app.on_message(filters.command("status"))
async def status_command(client, message: Message):
    """Check authorization status"""
    user_id = message.from_user.id
    
    if user_id == OWNER_ID:
        status = "👑 **Owner** - Full Access"
    elif user_id in authorized_users:
        status = "✅ **Authorized** - Full Access"
    else:
        status = "🚫 **Not Authorized** - Limited Access\n\nUse /request to request access"
    
    await message.reply(status)

# Owner Commands
@app.on_message(filters.command("auth"))
@owner_only
async def auth_user_command(client, message: Message):
    """Authorize a user"""
    try:
        user_id = int(message.text.split()[1])
        authorized_users.add(user_id)
        save_user_data()
        
        await message.reply(f"✅ User `{user_id}` has been authorized!")
        
        # Notify user
        try:
            await client.send_message(
                user_id,
                "🎉 **Access Granted!**\n\n"
                "You can now use all bot features!\n"
                "Type /help to see available commands."
            )
        except:
            pass
            
    except (IndexError, ValueError):
        await message.reply("❌ Usage: /auth <user_id>")
    except Exception as e:
        await message.reply(f"❌ Error: {str(e)}")

@app.on_message(filters.command("unauth"))
@owner_only
async def unauth_user_command(client, message: Message):
    """Unauthorize a user"""
    try:
        user_id = int(message.text.split()[1])
        authorized_users.discard(user_id)
        save_user_data()
        await message.reply(f"❌ User `{user_id}` has been unauthorized.")
    except (IndexError, ValueError):
        await message.reply("❌ Usage: /unauth <user_id>")
    except Exception as e:
        await message.reply(f"❌ Error: {str(e)}")

@app.on_message(filters.command("authgroup"))
@owner_only
async def auth_group_command(client, message: Message):
    """Authorize current group"""
    if message.chat.type not in [ChatType.GROUP, ChatType.SUPERGROUP]:
        await message.reply("❌ This command only works in groups!")
        return
    
    chat_id = message.chat.id
    authorized_groups.add(chat_id)
    save_user_data()
    await message.reply(f"✅ This group has been authorized!")

@app.on_message(filters.command("unauthgroup"))
@owner_only
async def unauth_group_command(client, message: Message):
    """Unauthorize current group"""
    if message.chat.type not in [ChatType.GROUP, ChatType.SUPERGROUP]:
        await message.reply("❌ This command only works in groups!")
        return
    
    chat_id = message.chat.id
    authorized_groups.discard(chat_id)
    save_user_data()
    await message.reply(f"❌ This group has been unauthorized.")

@app.on_message(filters.command("listusers"))
@owner_only
async def list_users_command(client, message: Message):
    """List all authorized users"""
    if not authorized_users:
        await message.reply("📋 No authorized users.")
        return
    
    user_list = "\n".join([f"• `{uid}`" for uid in authorized_users])
    await message.reply(f"📋 **Authorized Users ({len(authorized_users)}):**\n\n{user_list}")

@app.on_message(filters.command("listgroups"))
@owner_only
async def list_groups_command(client, message: Message):
    """List all authorized groups"""
    if not authorized_groups:
        await message.reply("📋 No authorized groups.")
        return
    
    group_list = "\n".join([f"• `{gid}`" for gid in authorized_groups])
    await message.reply(f"📋 **Authorized Groups ({len(authorized_groups)}):**\n\n{group_list}")

@app.on_message(filters.command("stats"))
@owner_only
async def stats_command(client, message: Message):
    """Show bot statistics"""
    stats_text = f"""
📊 **Bot Statistics**

👤 **Authorized Users:** {len(authorized_users)}
👥 **Authorized Groups:** {len(authorized_groups)}
💬 **Active Conversations:** {len(user_conversations)}
⚙️ **API Status:** {"✅ Connected" if AGENTROUTER_API_KEY else "❌ Not Configured"}

**Owner:** `{OWNER_ID}`
**Bot Uptime:** Running
"""
    await message.reply(stats_text)

@app.on_message(filters.command("broadcast"))
@owner_only
async def broadcast_command(client, message: Message):
    """Broadcast message to all authorized users"""
    if len(message.text.split(maxsplit=1)) < 2:
        await message.reply("❌ Usage: /broadcast <message>")
        return
    
    broadcast_msg = message.text.split(maxsplit=1)[1]
    success = 0
    failed = 0
    
    status_msg = await message.reply("📡 Broadcasting...")
    
    for user_id in authorized_users:
        try:
            await client.send_message(
                user_id,
                f"📢 **Broadcast from Owner:**\n\n{broadcast_msg}"
            )
            success += 1
        except:
            failed += 1
    
    await status_msg.edit(
        f"✅ Broadcast complete!\n\n"
        f"✅ Sent: {success}\n"
        f"❌ Failed: {failed}"
    )

# AI Chat Handler
@app.on_message(filters.text & filters.private & ~filters.command)
@authorized_only
async def handle_message(client, message: Message):
    """Handle regular text messages as AI chat"""
    user_id = message.from_user.id
    user_text = message.text
    
    # Initialize conversation history if needed
    if user_id not in user_conversations:
        user_conversations[user_id] = []
    
    # Add user message to history
    user_conversations[user_id].append({
        "role": "user",
        "content": user_text
    })
    
    # Show typing indicator
    await client.send_chat_action(message.chat.id, "typing")
    
    # Get AI response
    ai_response = ai_client.chat(user_conversations[user_id])
    
    if ai_response:
        # Add AI response to history
        user_conversations[user_id].append({
            "role": "assistant",
            "content": ai_response
        })
        
        # Limit conversation history to last 20 messages
        if len(user_conversations[user_id]) > 20:
            user_conversations[user_id] = user_conversations[user_id][-20:]
        
        await message.reply(ai_response, parse_mode=ParseMode.MARKDOWN)
    else:
        await message.reply("❌ Failed to get AI response. Please try again.")

# Group Chat Handler
@app.on_message(filters.text & filters.group & filters.reply)
@authorized_only
async def handle_group_message(client, message: Message):
    """Handle group messages when bot is mentioned or replied to"""
    # Only respond if bot is mentioned or replied to
    bot = await client.get_me()
    
    if message.reply_to_message and message.reply_to_message.from_user.id == bot.id:
        user_text = message.text
        
        await client.send_chat_action(message.chat.id, "typing")
        
        # Get AI response (no history in groups for simplicity)
        ai_response = ai_client.chat([{"role": "user", "content": user_text}])
        
        if ai_response:
            await message.reply(ai_response, parse_mode=ParseMode.MARKDOWN)

# Inline Mode Handler
@app.on_inline_query()
async def handle_inline_query(client, inline_query: InlineQuery):
    """Handle inline queries"""
    query = inline_query.query.strip()
    
    if not query:
        # Show help when query is empty
        results = [
            InlineQueryResultArticle(
                title="💡 How to use inline mode",
                description="Type your question after the bot username",
                input_message_content=InputTextMessageContent(
                    "Type your question after `@botusername` to get AI responses instantly!"
                )
            )
        ]
    else:
        # Get AI response for the query
        ai_response = ai_client.chat([{"role": "user", "content": query}], max_tokens=500)
        
        if ai_response:
            # Truncate for inline display
            description = ai_response[:100] + "..." if len(ai_response) > 100 else ai_response
            
            results = [
                InlineQueryResultArticle(
                    title=f"🤖 AI Response",
                    description=description,
                    input_message_content=InputTextMessageContent(
                        f"**Question:** {query}\n\n**Answer:**\n{ai_response}",
                        parse_mode=ParseMode.MARKDOWN
                    ),
                    thumb_url="https://cdn-icons-png.flaticon.com/512/4712/4712109.png"
                )
            ]
        else:
            results = [
                InlineQueryResultArticle(
                    title="❌ Error",
                    description="Failed to get AI response",
                    input_message_content=InputTextMessageContent(
                        "❌ Failed to get AI response. Please try again."
                    )
                )
            ]
    
    await inline_query.answer(results, cache_time=10)

# Callback Query Handler
@app.on_callback_query()
async def handle_callback(client, callback_query: CallbackQuery):
    """Handle button callbacks"""
    data = callback_query.data
    
    if data == "start_chat":
        await callback_query.message.reply(
            "💬 Great! Just send me any message and I'll respond with AI.\n\n"
            "Try asking me anything! 🚀"
        )
    elif data == "show_help":
        await help_command(client, callback_query.message)
    
    await callback_query.answer()

# Main execution
if __name__ == "__main__":
    # Validate configuration
    if not all([API_ID, API_HASH, BOT_TOKEN]):
        print("❌ Error: Missing required environment variables!")
        print("Please set API_ID, API_HASH, and BOT_TOKEN in .env file")
        exit(1)
    
    if not OWNER_ID:
        print("⚠️  Warning: OWNER_ID not set. Owner commands will not work!")
    
    if not AGENTROUTER_API_KEY:
        print("⚠️  Warning: AGENTROUTER_API_KEY not set. AI features will not work!")
    
    # Load user data
    load_user_data()
    
    # Add owner to authorized users
    if OWNER_ID:
        authorized_users.add(OWNER_ID)
    
    print("🚀 Starting bot...")
    print(f"👑 Owner ID: {OWNER_ID}")
    print(f"👤 Authorized Users: {len(authorized_users)}")
    print(f"👥 Authorized Groups: {len(authorized_groups)}")
    
    # Run the bot
    app.run()
