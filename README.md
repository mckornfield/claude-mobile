# Claude Mobile

Control Claude Code from your mobile device using email. Send tasks to Claude via email and receive notifications when work is complete.

## Features

- **Email-based task submission**: Send tasks to Claude by emailing your configured inbox
- **Mobile notifications**: Receive email notifications when Claude completes your tasks
- **Offline queueing**: Tasks queue up when your Mac is asleep and process when it wakes
- **Simple setup**: Uses standard IMAP/SMTP email protocols
- **Claude Code integration**: Uses Claude Code hooks for seamless notifications
- **Secure**: Sender-based authentication - only trusted email addresses can send tasks

## Quick Start

**New here?** See **[QUICKSTART.md](QUICKSTART.md)** for step-by-step instructions to get running in 5 minutes with your existing repository.

**Documentation:**
- **[QUICKSTART.md](QUICKSTART.md)** - Get started with your existing repo (recommended first read)
- **[SETUP.md](SETUP.md)** - Detailed setup instructions
- **[SECURITY.md](SECURITY.md)** - Security model and best practices
- **[iOS_SHORTCUTS.md](iOS_SHORTCUTS.md)** - Create iOS shortcuts for quick task sending

## How It Works

1. **Email Monitor**: Python daemon monitors your inbox for emails from trusted senders
2. **Task Queue**: Tasks are stored in SQLite database and processed sequentially
3. **Claude Runner**: Executes tasks using Claude Code CLI in your workspace
4. **Notifications**: Claude Code hook sends email when task completes

## Architecture

```
┌─────────────────┐
│  Your iPhone    │
│                 │
│  Send email ────┼──────────────────┐
│  with task      │                  │
└─────────────────┘                  │
        ▲                            │
        │                            ▼
        │                   ┌────────────────┐
        │                   │ Email Server   │
        │                   │ (Gmail, etc.)  │
        │                   └────────┬───────┘
        │                            │
        │                            │
┌───────┴────────┐                   │
│ Notification   │                   │
│ Email Sent     │                   │
└────────────────┘                   │
        ▲                            │
        │                            ▼
        │                   ┌────────────────────────┐
        │                   │   Your Mac/Linux Box   │
        │                   │                        │
        │                   │  ┌──────────────────┐  │
        │                   │  │  Email Monitor   │  │
        │                   │  │  (daemon.py)     │  │
        │                   │  └────────┬─────────┘  │
        │                   │           │            │
        │                   │           ▼            │
        │                   │  ┌──────────────────┐  │
        │                   │  │   Task Queue     │  │
        │                   │  │   (SQLite DB)    │  │
        │                   │  └────────┬─────────┘  │
        │                   │           │            │
        │                   │           ▼            │
        │                   │  ┌──────────────────┐  │
        │                   │  │  Claude Runner   │  │
        │                   │  │  (Claude Code)   │  │
        │                   │  └────────┬─────────┘  │
        │                   │           │            │
        │                   │           ▼            │
        │                   │  ┌──────────────────┐  │
        └───────────────────┼──│  Hook: Email     │  │
                            │  │  Notification    │  │
                            │  └──────────────────┘  │
                            │                        │
                            └────────────────────────┘
```

## Setup

### Prerequisites

- Python 3.9 or higher
- Claude Code CLI installed and configured
- Email account with IMAP/SMTP access (Gmail recommended)
- **Recommended**: A dedicated Google account for Claude tasks (see Best Practices below)

### Installation

1. Clone this repository:
```bash
cd /Users/mkornfield/dev/claude-mobile
```

2. Install Python dependencies:
```bash
# Install uv (fast package installer)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv pip install -e .
```

3. Copy example configuration files:
```bash
cp config.example.yaml config.yaml
cp .env.example .env
```

4. **RECOMMENDED**: Create a dedicated Google account for Claude tasks:
   - Go to https://accounts.google.com/signup
   - Create account (e.g., `claude-tasks@gmail.com`)
   - Enable 2-factor authentication
   - Generate App Password: https://support.google.com/accounts/answer/185833
   - See "Best Practices" section below for why this is recommended

5. Configure your email settings in `config.yaml`:

Edit `config.yaml` with your **dedicated Claude account** and **security settings**:
```yaml
email:
  imap_server: "imap.gmail.com"
  imap_port: 993
  smtp_server: "smtp.gmail.com"
  smtp_port: 587
  username: "claude-tasks@gmail.com"        # Dedicated account
  from_address: "claude-tasks@gmail.com"    # Same as username
  to_address: "your-personal@gmail.com"     # Your real email

  # IMPORTANT: Only emails from these addresses will be processed
  allowed_senders:
    - "your-personal@gmail.com"             # Your trusted email(s)

  # Optional: Subject prefix (leave empty for no prefix requirement)
  subject_prefix: ""
  require_subject_prefix: false

  poll_interval: 60

claude:
  workspace: "/Users/mkornfield/dev"
```

6. Store your email password securely in `.env`:
```bash
echo "CLAUDE_EMAIL_PASSWORD=your-app-password" > .env
```

### Running the Daemon

Start the daemon:
```bash
python daemon.py
```

Or run it in the background:
```bash
nohup python daemon.py > daemon.out 2>&1 &
```

Check queue status:
```bash
python daemon.py --status
```

## Usage

### Sending a Task from Your Phone

1. Open your email app on your iPhone
2. Compose a new email **from your personal email** (must be in `allowed_senders`)
3. **To**: `claude-tasks@gmail.com` (your dedicated account)
4. **Subject**: Any subject (no prefix required!)
5. **Body**: Your task instructions for Claude

Example email:
```
From: your-personal@gmail.com
To: claude-tasks@gmail.com
Subject: Add error handling to the API

Please review the API code in src/api/main.py and add proper
error handling for database connection failures. Make sure to
log errors and return appropriate status codes.
```

**Security Note**: Only emails from addresses in `allowed_senders` (configured in `config.yaml`) will be processed. This prevents unauthorized access to your Claude instance.

**Tip**: Save "claude-tasks@gmail.com" as a contact on your iPhone for quick access, or see the iOS Shortcuts guide (iOS_SHORTCUTS.md) for even faster task submission.

### Receiving Notifications

When Claude completes your task, you'll receive an email notification **at your personal email address** (configured in `to_address`):

```
From: claude-tasks@gmail.com
To: your-personal@gmail.com
Subject: ✓ Claude Task Complete: Add error handling to the API

Claude Code has completed your task!

Task ID: 42
Subject: Add error handling to the API
Completed: 2026-01-20 15:30:00

To assign a new task, send a new email to claude-tasks@gmail.com
from your trusted email address.
```

### Task Queueing

- Tasks are processed one at a time, in order
- If your Mac is asleep, tasks queue up and process when it wakes
- Use `python daemon.py --status` to see queued tasks

## Best Practices

### Use a Dedicated Google Account

**Highly Recommended**: Create a separate Google account specifically for Claude Mobile instead of using your personal email.

**Why a dedicated account?**

1. **Security Isolation**
   - App Password only affects the dedicated account
   - If compromised, your personal email remains secure
   - Can revoke and reset without disrupting personal email
   - Follows principle of least privilege

2. **Organization**
   - Claude tasks don't clutter your personal inbox
   - Easy to review task history in one place
   - Clean separation between personal and automation email
   - Can archive or delete task emails without affecting personal mail

3. **Debugging & Monitoring**
   - Check raw task emails without sorting through personal mail
   - View task patterns and frequency clearly
   - Logs reference only Claude-related activity
   - Easier to troubleshoot issues

4. **Flexibility**
   - Can share access with team members if needed
   - Different security policies for automation vs personal
   - Easy to migrate or recreate if needed
   - Can set up custom filters and rules

**Setup Example:**

```yaml
# config.yaml with dedicated account
email:
  username: "claude-tasks@gmail.com"      # Dedicated account (monitored)
  from_address: "claude-tasks@gmail.com"  # Sends notifications from here
  to_address: "your-personal@gmail.com"   # You receive notifications here
```

**Email Flow:**
```
Your Phone (your-personal@gmail.com)
  → Send task to claude-tasks@gmail.com
  → Mac monitors claude-tasks@gmail.com
  → Claude processes task
  → Notification sent from claude-tasks@gmail.com
  → You receive at your-personal@gmail.com
```

### Adding Dedicated Account to iPhone

**Option 1: Add as Contact**
- Save "Claude Tasks" contact with `claude-tasks@gmail.com`
- Quick access when composing emails

**Option 2: Add as Mail Account**
1. Settings → Mail → Accounts → Add Account → Google
2. Sign in with dedicated account
3. Disable Mail sync (don't need to receive)
4. Can now send from this account in Mail app

**Option 3: iOS Shortcut (Recommended)**
- See `iOS_SHORTCUTS.md` for creating a quick shortcut
- Send tasks with a single tap
- Pre-fills "CLAUDE:" subject prefix

## Running as a Service

### macOS (launchd)

Create `~/Library/LaunchAgents/com.claude.mobile.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.claude.mobile</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>/Users/mkornfield/dev/claude-mobile/daemon.py</string>
    </array>
    <key>WorkingDirectory</key>
    <string>/Users/mkornfield/dev/claude-mobile</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/Users/mkornfield/dev/claude-mobile/daemon.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/mkornfield/dev/claude-mobile/daemon.error.log</string>
</dict>
</plist>
```

Load the service:
```bash
launchctl load ~/Library/LaunchAgents/com.claude.mobile.plist
```

### Linux (systemd)

Create `/etc/systemd/system/claude-mobile.service`:

```ini
[Unit]
Description=Claude Mobile Daemon
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/claude-mobile
ExecStart=/usr/bin/python3 /path/to/claude-mobile/daemon.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable claude-mobile
sudo systemctl start claude-mobile
```

## Troubleshooting

### Email not being received

1. Check daemon is running: `python daemon.py --status`
2. Check logs: `tail -f claude_mobile.log`
3. **Verify sender is in `allowed_senders` in `config.yaml`**
4. Check you're sending FROM your personal email (the one in allowed_senders)
5. Look for "unauthorized sender" warnings in logs
6. Verify email settings in `config.yaml`
7. Check spam folder

**Most common issue**: Email sent from wrong account. Make sure you're sending from an address listed in `allowed_senders`.

### Claude Code not executing

1. Verify Claude Code is installed: `claude --version`
2. Check workspace path in `config.yaml`
3. Check daemon logs for errors
4. Try running Claude manually to verify it works

### Tasks stuck in queue

1. Check if a task is running: `python daemon.py --status`
2. Check for errors in logs
3. Tasks may timeout after 1 hour (configurable in `config.yaml`)

### Notifications not sending

1. Check email credentials in `.env`
2. Verify SMTP settings in `config.yaml`
3. Check hook script is executable: `ls -l hooks/send_email_notification.py`
4. Check Claude Code hooks configuration: `.claude/settings.json`

## File Structure

```
claude-mobile/
├── daemon.py                          # Main daemon orchestrator
├── task_queue.py                      # SQLite task queue manager
├── email_monitor.py                   # IMAP email monitoring
├── claude_runner.py                   # Claude Code task executor
├── hooks/
│   └── send_email_notification.py     # Email notification hook
├── .claude/
│   └── settings.json                  # Claude Code hooks config
├── config.yaml                        # Main configuration
├── .env                               # Environment variables (secrets)
├── requirements.txt                   # Python dependencies
├── claude_tasks.db                    # SQLite database (created automatically)
└── claude_mobile.log                  # Log file (created automatically)
```

## Configuration Reference

### config.yaml

```yaml
email:
  imap_server: "imap.gmail.com"        # IMAP server hostname
  imap_port: 993                       # IMAP port (usually 993 for SSL)
  smtp_server: "smtp.gmail.com"        # SMTP server hostname
  smtp_port: 587                       # SMTP port (usually 587 for TLS)
  username: "your@email.com"           # Email username
  password: ""                         # Leave empty, use .env instead
  from_address: "your@email.com"       # From address for notifications
  to_address: "mobile@email.com"       # Where to send notifications
  inbox_folder: "INBOX"                # IMAP folder to monitor

  # SECURITY: Allowed senders (recommended)
  allowed_senders:                     # Only process emails from these addresses
    - "trusted@email.com"              # Add your trusted email addresses here

  # Optional: Subject prefix
  subject_prefix: ""                   # Optional prefix (leave empty for no requirement)
  require_subject_prefix: false        # Set true to require prefix + sender auth

  poll_interval: 60                    # Seconds between inbox checks

claude:
  workspace: "/path/to/workspace"      # Working directory for Claude
  task_timeout: 3600                   # Task timeout in seconds
  binary_path: ""                      # Path to claude binary (empty = use PATH)

database:
  path: "./claude_tasks.db"            # SQLite database path

logging:
  path: "./claude_mobile.log"          # Log file path
  level: "INFO"                        # DEBUG, INFO, WARNING, ERROR
```

### .env

```bash
# Email password (recommended over config.yaml)
CLAUDE_EMAIL_PASSWORD=your-app-password

# Optional: Override config file path
CLAUDE_CONFIG_PATH=/path/to/config.yaml
```

## Security Notes

- **Sender Authentication**: Only emails from addresses in `allowed_senders` are processed
- This prevents unauthorized access to your Claude instance
- Never commit `config.yaml` or `.env` to version control
- Use App Passwords for Gmail (never your main password)
- Store passwords in `.env`, not in `config.yaml`
- Email is sent over TLS/SSL
- Task queue database is local to your machine
- Recommended: Use a dedicated email account for Claude tasks (see Best Practices)

## Future Enhancements

Potential improvements:
- Web interface for task management
- Push notifications via third-party services (Pushover, etc.)
- Support for attachments (send files to Claude)
- Task scheduling and recurring tasks
- Multi-user support
- Slack/Discord integration
- iOS Shortcuts integration

## License

MIT

## Contributing

Contributions welcome! This is an experimental project exploring mobile interfaces for Claude Code.
