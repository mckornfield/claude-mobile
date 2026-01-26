# Quick Start Guide

Get Claude Mobile running with your existing repository in 5 minutes.

## Overview

Claude Mobile runs as a daemon on your Mac, monitoring email and executing tasks in your chosen workspace. Here's how to set it up:

```
claude-mobile/          # This repo (daemon runs here)
  ├── daemon.py
  ├── config.yaml
  └── ...

your-project/          # Your actual work repository
  ├── src/
  ├── tests/
  └── ...             # Claude works here
```

## Step-by-Step Setup

### 1. Install Claude Mobile

```bash
# Install uv (if you don't have it)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone or keep claude-mobile wherever you want
cd /Users/mkornfield/dev/claude-mobile

# Install dependencies (uv is much faster than pip!)
uv pip install -e .

# Verify Claude Code is installed
claude --version
```

**What is uv?** A blazing-fast Python package installer (10-100x faster than pip). Learn more at https://github.com/astral-sh/uv

### 2. Create Dedicated Gmail Account (Recommended)

1. Go to https://accounts.google.com/signup
2. Create account: `your-name-claude@gmail.com` (or similar)
3. Done! (No App Password needed - we'll use OAuth2)

### 3. Set Up OAuth2 (One-Time, 10 min)

**Follow the detailed guide**: [OAUTH2_SETUP.md](OAUTH2_SETUP.md)

**Quick summary:**
1. Create Google Cloud Project
2. Enable Gmail API
3. Create OAuth2 credentials
4. Download `credentials.json`
5. Run `python oauth2_helper.py your-email@gmail.com`
6. Authorize in browser (opens automatically)
7. Done! `token.json` is created automatically

**Why OAuth2?** More secure than App Passwords, modern standard, auto-refreshing tokens.

### 4. Configure

```bash
# Copy example configs
cp config.example.yaml config.yaml
cp .env.example .env

# Edit config.yaml
nano config.yaml  # or use your preferred editor
```

**Key config.yaml settings:**

```yaml
email:
  username: "your-name-claude@gmail.com"    # Dedicated account
  from_address: "your-name-claude@gmail.com"
  to_address: "your-personal@gmail.com"     # Your real email

  # OAuth2 (already set up in step 3)
  use_oauth2: true
  oauth2_credentials_path: "credentials.json"
  oauth2_token_path: "token.json"

  # IMPORTANT: Only you can send tasks
  allowed_senders:
    - "your-personal@gmail.com"             # Your iPhone/personal email

  subject_prefix: ""
  require_subject_prefix: false
  poll_interval: 60

claude:
  # Point to YOUR actual project directory
  workspace: "/Users/mkornfield/dev/your-project"
  task_timeout: 3600
  binary_path: ""
```

**Important**: Set `workspace` to your actual project directory where you want Claude to work!

### 5. Test the Setup

```bash
# Test configuration
python daemon.py --status

# Should see:
# Queue Status: 0 queued, no tasks running
```

### 6. Start the Daemon

```bash
# Run in foreground (recommended for first test)
python daemon.py

# You should see:
# Starting Claude Mobile Daemon
# Email monitor thread started
# Task processor thread started
# Daemon is running. Press Ctrl+C to stop.
```

### 7. Send Your First Task

From your iPhone:

1. Open Mail app
2. New email:
   - **From**: your-personal@gmail.com (the email in `allowed_senders`)
   - **To**: your-name-claude@gmail.com (your dedicated account)
   - **Subject**: `Check project status`
   - **Body**: `Please run git status and tell me if there are any uncommitted changes`
3. Send!

### 8. Watch It Work

In the terminal running the daemon, you should see:

```
INFO - New task from your-personal@gmail.com: Check project status
INFO - Processing task 1: Check project status
INFO - Task 1 completed successfully
INFO - Sent notification email to your-personal@gmail.com
```

Check your personal email - you should receive a completion notification!

---

## Working with Multiple Repositories

### Option 1: Change Workspace in Config (Simple)

Edit `config.yaml` when switching projects:

```yaml
claude:
  workspace: "/Users/mkornfield/dev/current-project"
```

Restart daemon after changing:
```bash
# Ctrl+C to stop, then:
python daemon.py
```

### Option 2: Project-Specific Instructions (Better)

Keep workspace generic and use task instructions:

```yaml
claude:
  workspace: "/Users/mkornfield/dev"  # Parent directory
```

Then in your email tasks, specify the project:

```
Subject: Fix tests in mobile app
Body:
Please cd into /Users/mkornfield/dev/my-mobile-app and run the tests.
Fix any failures you find.
```

### Option 3: Multiple Claude Mobile Instances (Advanced)

Run separate instances for different projects:

```bash
# Create project-specific configs
cp config.yaml config.project-a.yaml
cp config.yaml config.project-b.yaml

# Edit each config with different workspace
# Then run:
python daemon.py --config config.project-a.yaml
python daemon.py --config config.project-b.yaml
```

---

## Example Workflows

### Workflow 1: Morning Standup

**Email from phone:**
```
Subject: Morning standup
Body:
Please provide a summary of:
1. What branches exist
2. What's on main vs my current branch
3. Any uncommitted changes
4. Any pending TODOs in the code
```

### Workflow 2: Fix Test Failures

**Email from phone:**
```
Subject: Fix failing tests
Body:
Run all tests. If any fail, investigate and fix them.
Run tests again until everything passes.
```

### Workflow 3: Code Review Prep

**Email from phone:**
```
Subject: Prep for code review
Body:
Please:
1. Run linter and fix any issues
2. Check for any console.logs or debug code
3. Make sure all tests pass
4. Create a summary of changes since main branch
```

### Workflow 4: Emergency Fix

**Email from phone:**
```
Subject: URGENT: Fix production bug
Body:
There's a bug in the login flow. Users can't log in.
Please:
1. Check recent changes to auth.js
2. Look for any obvious issues
3. Check error logs if available
4. Propose a fix
```

---

## Repository Integration Best Practices

### 1. Add Claude Mobile Info to Your Project

In your actual project, optionally create `.claude/settings.json`:

```bash
# In YOUR project directory
cd /Users/mkornfield/dev/your-project
mkdir .claude
```

**your-project/.claude/settings.json:**
```json
{
  "context": {
    "project_name": "My Awesome Project",
    "tech_stack": "React, TypeScript, Node.js",
    "test_command": "npm test",
    "build_command": "npm run build",
    "lint_command": "npm run lint"
  }
}
```

Now Claude has project context when working there!

### 2. Git Integration

Claude respects your git setup. Make sure:

```bash
# Your project has git configured
cd /Users/mkornfield/dev/your-project
git config user.name
git config user.email

# Claude will use these when committing
```

### 3. Environment Variables

If your project needs env vars:

```bash
# In your project directory
cd /Users/mkornfield/dev/your-project
echo "API_KEY=your-key" > .env.local

# Claude will see these when running in your workspace
```

### 4. Project-Specific TODOs

Create a `.claude-tasks.md` in your project:

**your-project/.claude-tasks.md:**
```markdown
# Common Tasks for This Project

## Testing
- Run tests: `npm test`
- Run specific test: `npm test -- auth.test.js`
- Coverage: `npm run test:coverage`

## Building
- Dev build: `npm run dev`
- Prod build: `npm run build`

## Linting
- Check: `npm run lint`
- Fix: `npm run lint:fix`

## Common Issues
- If tests fail with "port in use", run `killall node`
- Database needs to be running: `docker-compose up db`
```

Then reference in tasks: "See .claude-tasks.md for test commands"

---

## Running as a Background Service

Once you've tested and it works, set it up to run automatically.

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
    <key>EnvironmentVariables</key>
    <dict>
        <key>PATH</key>
        <string>/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
    </dict>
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

Load and start:
```bash
launchctl load ~/Library/LaunchAgents/com.claude.mobile.plist
launchctl start com.claude.mobile

# Check status
launchctl list | grep claude

# View logs
tail -f /Users/mkornfield/dev/claude-mobile/daemon.log
```

Stop service:
```bash
launchctl stop com.claude.mobile
launchctl unload ~/Library/LaunchAgents/com.claude.mobile.plist
```

---

## Troubleshooting

### "No module named 'yaml'"

```bash
uv pip install -e .
```

### "Claude Code not found"

```bash
# Install Claude Code first
# Or set binary_path in config.yaml if it's in a custom location
which claude
```

### "Email login failed" or "OAuth2 authentication failed"

**OAuth2 (default)**:
1. Re-run OAuth2 setup: `python oauth2_helper.py your-email@gmail.com`
2. Check `credentials.json` exists in project root
3. Check `token.json` was created
4. Verify `use_oauth2: true` in config.yaml

**Legacy Password Auth** (if you set `use_oauth2: false`):
1. Check you're using App Password, not regular password
2. Verify CLAUDE_EMAIL_PASSWORD in .env

### "Email not being processed"

1. Check logs: `tail -f claude_mobile.log`
2. Look for "unauthorized sender" warnings
3. Verify sender email is in `allowed_senders` in config.yaml
4. Make sure you're sending FROM your personal email

### "Task executed but no notification"

1. Check hook script: `ls -l hooks/send_email_notification.py`
2. Verify `.claude/settings.json` exists
3. Check SMTP settings in config.yaml
4. Look for errors in logs

### "Working in wrong directory"

Check `workspace` in config.yaml points to your project:

```bash
# Should show your project directory
grep workspace config.yaml
```

---

## Next Steps

1. **Set up iOS Shortcuts**: See `iOS_SHORTCUTS.md` for quick task sending
2. **Read security docs**: See `SECURITY.md` for best practices
3. **Explore hooks**: Add custom hooks in `.claude/settings.json`
4. **Multiple projects**: Set up project-specific configurations

## Example: Complete First-Time Setup

```bash
# 0. Install uv (if needed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 1. Install dependencies
cd /Users/mkornfield/dev/claude-mobile
uv pip install -e .

# 2. Configure
cp config.example.yaml config.yaml
cp .env.example .env

# 3. Edit config
# - Set email credentials
# - Add your personal email to allowed_senders
# - Set workspace to your project path

# 4. Edit .env
echo "CLAUDE_EMAIL_PASSWORD=your-app-password" > .env

# 5. Test
python daemon.py --status

# 6. Run
python daemon.py

# 7. From phone: Send test email
# From: your-personal@gmail.com
# To: your-claude@gmail.com
# Subject: Test
# Body: Please run git status

# 8. Watch logs and receive notification!
```

You're ready to go! 🚀

## Tips for Success

- **Start simple**: Test with "git status" or similar safe commands
- **Monitor logs**: Keep an eye on `claude_mobile.log` at first
- **Iterate**: Start with one project, expand as you get comfortable
- **Use shortcuts**: Set up iOS shortcuts for common tasks (see iOS_SHORTCUTS.md)
- **Be specific**: The more detailed your task description, the better results

Happy automating! 📱💻
