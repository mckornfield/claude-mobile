# 👋 Start Here

Welcome to Claude Mobile! This system lets you control Claude Code from your iPhone via email.

## 📖 Where to Start

### Brand New?
→ **Read [QUICKSTART.md](QUICKSTART.md)** (5 min setup)

### Want Details?
→ **Read [SETUP.md](SETUP.md)** (Complete setup guide)

### Concerned About Security?
→ **Read [SECURITY.md](SECURITY.md)** (Security model explained)

### Using iOS?
→ **Read [iOS_SHORTCUTS.md](iOS_SHORTCUTS.md)** (One-tap task sending)

## 🚀 Quick Overview

1. **Create dedicated Gmail account** (`your-name-claude@gmail.com`)
2. **Install dependencies**: `uv pip install -e .` (or `pip install -e .`)
3. **Configure**: Edit `config.yaml` with your emails
4. **Run daemon**: `python daemon.py`
5. **Send email from phone** → Claude executes → You get notification

## 💡 Example Use Cases

**From your iPhone:**
- "Run tests and fix failures" → sends email → Claude does it → notifies you
- "Check git status" → sends email → Claude reports back
- "Deploy to staging" → sends email → Claude deploys → confirms

## 🔒 Security

Only emails from addresses in your `allowed_senders` config can trigger tasks. See [SECURITY.md](SECURITY.md) for details.

## 📱 Workflow

```
Your Phone               Dedicated Gmail              Your Mac
(personal email)         (claude-tasks@)              (running daemon)
     │                         │                            │
     ├─── Send task ──────────>│                            │
     │                         ├─── Monitor inbox ─────────>│
     │                         │                            ├─ Check sender ✓
     │                         │                            ├─ Run Claude Code
     │                         │<─── Send notification ─────┤
     │<─── Receive result ─────┤                            │
```

## 📚 Full Documentation

- [README.md](README.md) - Full project documentation
- [QUICKSTART.md](QUICKSTART.md) - Get running in 5 minutes ⭐
- [SETUP.md](SETUP.md) - Detailed setup guide
- [SECURITY.md](SECURITY.md) - Security model
- [iOS_SHORTCUTS.md](iOS_SHORTCUTS.md) - iOS automation

**Ready?** → [QUICKSTART.md](QUICKSTART.md)
