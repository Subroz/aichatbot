# 🏗️ Bot Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Telegram Platform                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Users   │  │  Groups  │  │  Inline  │  │ BotFather│   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘   │
└───────┼─────────────┼─────────────┼─────────────┼─────────┘
        │             │             │             │
        └─────────────┴─────────────┴─────────────┘
                      │
        ┌─────────────▼─────────────┐
        │    Pyrogram MTProto       │
        │    (Bot Framework)        │
        └─────────────┬─────────────┘
                      │
        ┌─────────────▼─────────────┐
        │   telegram_bot.py         │
        │   (Main Application)      │
        │                           │
        │  ┌─────────────────────┐  │
        │  │  Command Handlers   │  │
        │  ├─────────────────────┤  │
        │  │  Message Handlers   │  │
        │  ├─────────────────────┤  │
        │  │  Inline Handlers    │  │
        │  ├─────────────────────┤  │
        │  │  Auth System        │  │
        │  ├─────────────────────┤  │
        │  │  Conversation Mgmt  │  │
        │  └─────────────────────┘  │
        └─────────┬─────────┬───────┘
                  │         │
        ┌─────────▼───┐   ┌▼──────────────┐
        │ user_data   │   │  AgentRouter  │
        │   .json     │   │    API        │
        │ (Storage)   │   │               │
        └─────────────┘   │  ┌─────────┐  │
                          │  │ Claude  │  │
                          │  │ Sonnet  │  │
                          │  │   4     │  │
                          │  └─────────┘  │
                          └───────────────┘
```

## Component Breakdown

### 1. Telegram Layer
```
┌─────────────────────────────────┐
│     Telegram Bot API            │
│                                 │
│  • Receives messages            │
│  • Sends responses              │
│  • Handles inline queries       │
│  • Manages bot commands         │
└─────────────────────────────────┘
```

### 2. Pyrogram Framework
```
┌─────────────────────────────────┐
│     Pyrogram Client             │
│                                 │
│  • MTProto protocol handler     │
│  • Session management           │
│  • Message routing              │
│  • Event handling               │
└─────────────────────────────────┘
```

### 3. Application Core
```
┌─────────────────────────────────────────┐
│     Main Bot Application                │
│                                         │
│  ┌────────────────────────────────┐    │
│  │  Authorization System          │    │
│  │  • User auth                   │    │
│  │  • Group auth                  │    │
│  │  • Owner privileges            │    │
│  │  • Request handling            │    │
│  └────────────────────────────────┘    │
│                                         │
│  ┌────────────────────────────────┐    │
│  │  Command Router                │    │
│  │  • /start, /help               │    │
│  │  • /chat, /clear               │    │
│  │  • /auth, /stats (owner)       │    │
│  │  • /broadcast (owner)          │    │
│  └────────────────────────────────┘    │
│                                         │
│  ┌────────────────────────────────┐    │
│  │  Message Handler               │    │
│  │  • Private messages            │    │
│  │  • Group messages              │    │
│  │  • Context management          │    │
│  └────────────────────────────────┘    │
│                                         │
│  ┌────────────────────────────────┐    │
│  │  Inline Query Handler          │    │
│  │  • Query processing            │    │
│  │  • Result formatting           │    │
│  │  • Response sending            │    │
│  └────────────────────────────────┘    │
└─────────────────────────────────────────┘
```

### 4. AI Integration Layer
```
┌─────────────────────────────────┐
│   AgentRouter AI Client         │
│                                 │
│  • API request formatting       │
│  • Authentication handling      │
│  • Response parsing             │
│  • Error handling               │
│  • Timeout management           │
└─────────────────────────────────┘
```

### 5. Data Storage
```
┌─────────────────────────────────┐
│     Data Persistence            │
│                                 │
│  user_data.json:                │
│  {                              │
│    "users": [123, 456],         │
│    "groups": [-1001234]         │
│  }                              │
│                                 │
│  In-Memory:                     │
│  • user_conversations{}         │
│  • authorized_users{}           │
│  • authorized_groups{}          │
└─────────────────────────────────┘
```

## Data Flow

### 1. User Message Flow
```
User sends message
      ↓
Telegram API
      ↓
Pyrogram receives
      ↓
Authorization check
      ↓
   [Authorized?]
   ├─ No → Send "Not authorized" message
   └─ Yes ↓
      Add to conversation history
      ↓
   Send typing indicator
      ↓
   Call AgentRouter API
      ↓
   [API Response?]
   ├─ Success → Add to history → Send to user
   └─ Error → Send error message
```

### 2. Inline Query Flow
```
User types @bot query
      ↓
Telegram sends inline query
      ↓
Pyrogram receives
      ↓
   [Query empty?]
   ├─ Yes → Show help
   └─ No ↓
      Call AgentRouter API
      ↓
   [API Response?]
   ├─ Success → Format result → Send inline results
   └─ Error → Send error result
```

### 3. Authorization Request Flow
```
New user sends /request
      ↓
Bot extracts user info
      ↓
Send notification to owner
      ↓
Confirm to user
      ↓
[Owner approves with /auth ID]
      ↓
Add user to authorized_users
      ↓
Save to user_data.json
      ↓
Notify user of approval
```

### 4. Broadcast Flow
```
Owner sends /broadcast message
      ↓
Extract message content
      ↓
Loop through authorized_users
      ↓
For each user:
   Try send → Success/Fail count
      ↓
Send final report to owner
```

## Authentication Flow

```
┌─────────────────────────────────────────────┐
│            Message Received                 │
└────────────┬────────────────────────────────┘
             │
             ▼
    ┌────────────────┐
    │  Check if      │
    │  Owner?        │
    └────┬───────┬───┘
         │       │
     Yes │       │ No
         │       │
         ▼       ▼
    ┌────────┐  ┌──────────────┐
    │ Allow  │  │ Check if     │
    │ All    │  │ Group Chat?  │
    └────────┘  └───┬──────┬───┘
                    │      │
                Yes │      │ No
                    │      │
                    ▼      ▼
         ┌─────────────┐  ┌──────────────┐
         │ Check Group │  │ Check User   │
         │ Authorized? │  │ Authorized?  │
         └──┬──────┬───┘  └──┬───────┬───┘
            │      │         │       │
        Yes │      │ No  Yes │       │ No
            │      │         │       │
            ▼      ▼         ▼       ▼
        ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐
        │Allow │ │Deny  │ │Allow │ │Deny  │
        └──────┘ └──────┘ └──────┘ └──────┘
```

## Conversation Context Management

```
User 1 Conversation:
┌────────────────────────────────┐
│ [                              │
│   {role: "user", content: "Q1"}│
│   {role: "assistant", "A1"}    │
│   {role: "user", content: "Q2"}│
│   {role: "assistant", "A2"}    │
│   ...                          │
│ ]                              │
└────────────────────────────────┘

User 2 Conversation:
┌────────────────────────────────┐
│ [                              │
│   {role: "user", content: "Q"}│
│   {role: "assistant", "A"}     │
│ ]                              │
└────────────────────────────────┘

Each user has isolated conversation history
Maintains context across messages
Limited to last 20 messages
```

## Deployment Architecture

### Simple Deployment
```
┌─────────────────────────┐
│   Linux Server          │
│                         │
│  ┌──────────────────┐   │
│  │  Screen/Tmux     │   │
│  │                  │   │
│  │  ┌────────────┐  │   │
│  │  │ Bot Process│  │   │
│  │  └────────────┘  │   │
│  └──────────────────┘   │
└─────────────────────────┘
```

### Systemd Deployment
```
┌─────────────────────────┐
│   Linux Server          │
│                         │
│  ┌──────────────────┐   │
│  │  Systemd         │   │
│  │                  │   │
│  │  ┌────────────┐  │   │
│  │  │ Bot Service│  │   │
│  │  │ (Auto      │  │   │
│  │  │  Restart)  │  │   │
│  │  └────────────┘  │   │
│  └──────────────────┘   │
│                         │
│  Logs → /var/log/       │
└─────────────────────────┘
```

### Docker Deployment
```
┌──────────────────────────┐
│   Docker Host            │
│                          │
│  ┌───────────────────┐   │
│  │  Docker Container │   │
│  │                   │   │
│  │  ┌─────────────┐  │   │
│  │  │ Bot Process │  │   │
│  │  └─────────────┘  │   │
│  │                   │   │
│  │  Volumes:         │   │
│  │  • /app/data      │───┼─→ ./data
│  │  • /*.session     │───┼─→ ./session
│  └───────────────────┘   │
└──────────────────────────┘
```

## Error Handling Strategy

```
┌──────────────────────────────────┐
│       Bot Operation              │
└────────────┬─────────────────────┘
             │
             ▼
     ┌───────────────┐
     │  Try Execute  │
     └───┬───────────┘
         │
    ┌────▼────┐
    │ Success?│
    └─┬─────┬─┘
      │     │
   Yes│     │No
      │     │
      ▼     ▼
   ┌────┐  ┌──────────────────┐
   │Done│  │ Log Error        │
   └────┘  │ Send User Message│
           │ Continue Running │
           └──────────────────┘

Never crashes - always recovers
Logs all errors for debugging
User-friendly error messages
```

## Security Layers

```
┌─────────────────────────────────────┐
│         Layer 1: Owner Check        │
│  Is user the owner? → Full Access   │
└───────────────┬─────────────────────┘
                │ No
                ▼
┌─────────────────────────────────────┐
│      Layer 2: User Authorization    │
│  Is user authorized? → Chat Access  │
└───────────────┬─────────────────────┘
                │ No
                ▼
┌─────────────────────────────────────┐
│      Layer 3: Group Authorization   │
│  Is group authorized? → Group Access│
└───────────────┬─────────────────────┘
                │ No
                ▼
┌─────────────────────────────────────┐
│       Layer 4: Access Denied        │
│  Send "Not Authorized" message      │
└─────────────────────────────────────┘
```

## Scalability Considerations

### Current Architecture (Single Instance)
- Suitable for 100-1000 users
- In-memory conversation storage
- JSON file for persistence
- Single bot instance

### Future Scaling Options

#### Option 1: Database Backend
```
Replace JSON with PostgreSQL:
• Handles 10,000+ users
• Persistent conversations
• Multiple bot instances possible
```

#### Option 2: Redis for Sessions
```
Use Redis for conversations:
• Fast in-memory storage
• Shared across instances
• Automatic expiration
```

#### Option 3: Message Queue
```
Add RabbitMQ/Redis Queue:
• Distribute message processing
• Multiple worker instances
• Handle traffic spikes
```

## Performance Optimization

### Current Optimizations
1. Conversation history limited to 20 messages
2. Inline query cache (10 seconds)
3. Typing indicators (UX feedback)
4. Efficient auth checks

### Monitoring Points
- Message processing time
- API response time
- Memory usage per user
- Active conversation count
- Error rate

## Backup Strategy

```
┌──────────────────┐
│  Production Bot  │
└────────┬─────────┘
         │
    Daily Cron
         │
         ▼
┌──────────────────┐
│ Backup Script    │
│                  │
│ • user_data.json │
│ • .session file  │
│ • logs           │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Backup Storage   │
│                  │
│ • Local copies   │
│ • Cloud storage  │
│ • Dated archives │
└──────────────────┘
```

---

This architecture is designed for:
✅ Reliability
✅ Maintainability
✅ Scalability
✅ Security
✅ User Experience

Ready to deploy? Check DEPLOYMENT.md! 🚀
