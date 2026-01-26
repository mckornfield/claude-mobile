# Quick Setup Guide

## Step 1: Create a Dedicated Google Account (Recommended)

**Why a dedicated account?**
- Security: App Password isolated from personal email
- Organization: Claude tasks don't clutter your personal inbox
- Easy debugging: Clear task history separate from personal mail
- Revokable: Can reset without affecting personal email

### Create the Account:

1. Go to https://accounts.google.com/signup
2. Create a new Gmail account (e.g., `claude-tasks@gmail.com`, `yourname-claude@gmail.com`)
3. Complete the setup

### Enable 2-Factor Authentication:

1. Go to https://myaccount.google.com/security
2. Enable 2-Step Verification
3. Follow the prompts to set up

### Generate App Password:

1. Go to https://myaccount.google.com/apppasswords
2. Select "Mail" and your device
3. Copy the 16-character password (you'll use this in Step 3)

**Save this App Password** - you'll need it for the `.env` file.

## Step 2: Install Dependencies

```bash
# Install uv (if you don't have it yet)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install project dependencies
cd /Users/mkornfield/dev/claude-mobile
uv pip install -e .
```

**Note**: `uv` is a fast Python package installer (10-100x faster than pip). If you prefer pip, you can use `pip install -e .` instead.

## Step 3: Configure Email

```bash
# Copy example files
cp config.example.yaml config.yaml
cp .env.example .env
```

### Edit config.yaml:

Update the email section with **IMPORTANT SECURITY SETTINGS**:

```yaml
email:
  username: "claude-tasks@gmail.com"      # Your DEDICATED account
  from_address: "claude-tasks@gmail.com"  # Same as username
  to_address: "your-personal@gmail.com"   # Your REAL email (gets notifications)

  # SECURITY: Only process emails from these trusted senders
  allowed_senders:
    - "your-personal@gmail.com"           # YOUR personal email address

  # Optional: Subject prefix (leave empty to allow any subject)
  subject_prefix: ""
  require_subject_prefix: false

  poll_interval: 60
```

**Important Security Notes:**
- **`allowed_senders`** is your PRIMARY security control
- Only emails FROM addresses in this list will be processed as tasks
- This prevents random people from sending commands to your Claude instance
- You can add multiple trusted email addresses if needed
- The entire email body is treated as the prompt (no prefix needed!)

### Edit .env:

Add your App Password:

```bash
CLAUDE_EMAIL_PASSWORD=xxxx xxxx xxxx xxxx
```

### How the Email Flow Works:

```
Your Phone (your-personal@gmail.com)
  ↓ Send ANY email to...
claude-tasks@gmail.com (monitored by Mac)
  ↓ Checks: Is sender in allowed_senders? ✓
  ↓ Claude processes entire email body as task
  ↓ Sends notification from...
Your Phone (your-personal@gmail.com) receives notification
```

**No "CLAUDE:" prefix needed!** Just email claude-tasks@gmail.com from your personal account.

## Step 4: Add Dedicated Account to iPhone (Optional)

This makes it easier to send tasks from your phone.

### Option A: Add as Mail Account

1. Open **Settings** → **Mail** → **Accounts** → **Add Account**
2. Select **Google**
3. Sign in with your dedicated account (`claude-tasks@gmail.com`)
4. **Disable Mail sync** (you don't need to receive mail here)
5. Now you can compose emails from this account in Mail app

### Option B: Just Use Contact

1. Save contact: "Claude Tasks" → `claude-tasks@gmail.com`
2. Compose new email from your personal account
3. Send to "Claude Tasks" contact

### Option C: iOS Shortcut (Most Convenient)

See the iOS_SHORTCUTS.md guide for creating a quick shortcut to send tasks.

## Step 5: Test the Setup

```bash
# Verify Claude Code is installed
claude --version

# Test database creation
python -c "from task_queue import TaskQueue; TaskQueue('test.db')"

# Check configuration
python daemon.py --status
```

## Step 6: Send a Test Email

1. From your phone (using your-personal@gmail.com), compose a new email
2. **To**: `claude-tasks@gmail.com` (your dedicated account)
3. **Subject**: `Test from mobile` (any subject works!)
4. **Body**: `Please create a file called test.txt with the content "Hello from Claude Mobile!"`
5. Send the email

**Note**: No "CLAUDE:" prefix needed! The system uses sender authentication instead.

## Step 7: Run the Daemon

```bash
# Start in foreground (see logs in terminal)
python daemon.py

# Or run in background
nohup python daemon.py > daemon.out 2>&1 &
```

## Step 8: Check Status

```bash
# View queue status
python daemon.py --status

# View logs
tail -f claude_mobile.log
```

## Verification Checklist

- [ ] Dedicated Google account created (e.g., claude-tasks@gmail.com)
- [ ] 2FA enabled on dedicated account
- [ ] App Password generated
- [ ] Python dependencies installed
- [ ] Claude Code CLI installed and working
- [ ] config.yaml created with dedicated account settings
- [ ] .env created with App Password
- [ ] Dedicated account added to iPhone (optional)
- [ ] Daemon starts without errors
- [ ] Test email sent to dedicated account
- [ ] Task received and queued
- [ ] Task executed successfully
- [ ] Notification email received at personal address

## Common Issues

**"Module not found" errors**: Run `uv pip install -e .` (or `pip install -e .`)

**"Email login failed"**:
- Gmail: Use App Password, not regular password
- Enable "Less secure app access" if needed
- Check username/password in config

**"Claude Code not found"**:
- Install Claude Code: https://www.claude.com/claude-code
- Or set `binary_path` in config.yaml

**No emails being processed**:
- Check sender email is in `allowed_senders` in config.yaml
- Check logs: `tail -f claude_mobile.log` (will show "unauthorized sender" warnings)
- Verify you're sending from your personal email (the one in allowed_senders)
- Verify IMAP settings

## Next Steps

Once setup is working:

1. **Run as a service**: See README.md for launchd/systemd setup
2. **Customize**: Adjust poll interval, workspace path, etc.
3. **Test from mobile**: Send various tasks from your phone
4. **Monitor logs**: Keep an eye on `claude_mobile.log` for issues

## Email Template for Testing

Save this as a contact or draft on your phone for quick testing:

```
From: your-personal@gmail.com (must be in allowed_senders!)
To: claude-tasks@gmail.com
Subject: [any subject - no prefix needed!]

[Your task instructions for Claude]
```

Examples:
- `To: claude-tasks@gmail.com, Subject: Check git status, Body: Please run git status and report any uncommitted changes`
- `To: claude-tasks@gmail.com, Subject: Run tests, Body: Run all tests and fix any failures`
- `To: claude-tasks@gmail.com, Subject: Fix linting, Body: Fix linting errors in main.py`

**Key Points**:
- Send FROM your personal email (the one configured in `allowed_senders`)
- Send TO your dedicated Claude account (`claude-tasks@gmail.com`)
- No "CLAUDE:" prefix needed - any subject works!
- Entire email body is the prompt for Claude
- Notifications will be sent to your personal email (configured in `to_address`)
