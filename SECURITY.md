# Security Model

Claude Mobile uses **sender-based authentication** to ensure only authorized users can execute tasks.

## How Security Works

### Primary Security: Allowed Senders

The system **only processes emails from trusted sender addresses**. This is configured in `config.yaml`:

```yaml
email:
  allowed_senders:
    - "your-personal@gmail.com"
    - "another-trusted@email.com"
```

**How it works:**
1. Email arrives at your dedicated Claude account (`claude-tasks@gmail.com`)
2. System extracts the sender email address from the `From:` header
3. Checks if sender is in the `allowed_senders` list (case-insensitive)
4. If **YES**: Email body is processed as a task
5. If **NO**: Email is ignored and warning is logged

**Benefits:**
- Prevents unauthorized access to your Claude instance
- No need to remember special subject prefixes
- Clean, natural email workflow
- Can add multiple trusted addresses (work email, personal email, etc.)

### Optional: Subject Prefix

You can optionally require a subject prefix for additional filtering:

```yaml
email:
  subject_prefix: "TASK:"              # Optional prefix
  require_subject_prefix: true         # Enforce prefix requirement
```

When `require_subject_prefix: true`:
- Email must be from allowed sender **AND** have the prefix
- Useful if you want to send both task and non-task emails to the same account

When `require_subject_prefix: false` (recommended):
- Any email from allowed sender is processed
- Entire email body becomes the prompt
- Simpler, more natural workflow

## Security Best Practices

### 1. Use a Dedicated Google Account

**Strongly Recommended**: Create a separate account for Claude tasks.

```yaml
email:
  username: "claude-tasks@gmail.com"     # Dedicated account
  from_address: "claude-tasks@gmail.com"
  to_address: "your-personal@gmail.com"
```

**Why?**
- App Password is isolated to automation account
- If compromised, personal email is unaffected
- Easy to revoke and recreate
- Clean separation of concerns

### 2. Use App Passwords (Never Regular Passwords)

For Gmail:
1. Enable 2-Factor Authentication
2. Generate App Password at https://myaccount.google.com/apppasswords
3. Store in `.env` file (never in config.yaml or version control)

```bash
# .env
CLAUDE_EMAIL_PASSWORD=xxxx xxxx xxxx xxxx
```

### 3. Limit Allowed Senders

Only add email addresses you personally control:

```yaml
# Good - only your own emails
allowed_senders:
  - "you@personal.com"
  - "you@work.com"

# Bad - too permissive
allowed_senders:
  - "@gmail.com"  # Never use wildcards or domains!
```

### 4. Keep Credentials Secure

**DO:**
- Store passwords in `.env` file
- Add `.env` and `config.yaml` to `.gitignore`
- Use `chmod 600 .env` to restrict file permissions
- Rotate App Passwords periodically

**DON'T:**
- Commit credentials to git
- Share `config.yaml` or `.env` files
- Use your main Gmail password
- Store passwords in code or documentation

### 5. Monitor Logs

Check logs regularly for unauthorized access attempts:

```bash
tail -f claude_mobile.log
```

Look for warnings like:
```
WARNING: Email from unauthorized sender bob@example.com, skipping
```

## Email Flow (Secure)

```
┌─────────────────────────────────────────────────────────────┐
│ Step 1: Send Email                                          │
│ From: your-personal@gmail.com (trusted sender)              │
│ To: claude-tasks@gmail.com                                  │
│ Subject: Any subject                                        │
│ Body: Your task for Claude                                  │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 2: Email Arrives                                       │
│ Mac daemon polls claude-tasks@gmail.com inbox               │
│ Finds new unread email                                      │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 3: Security Check                                      │
│ Extract sender: your-personal@gmail.com                     │
│ Check: Is sender in allowed_senders? ✓ YES                  │
│ Optional: Check subject prefix if required                  │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 4: Process Task                                        │
│ Add to queue                                                │
│ Execute with Claude Code                                    │
│ Mark email as read                                          │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 5: Send Notification                                   │
│ From: claude-tasks@gmail.com                                │
│ To: your-personal@gmail.com                                 │
│ Subject: ✓ Task Complete                                    │
└─────────────────────────────────────────────────────────────┘
```

## Attack Scenarios & Mitigations

### Scenario 1: Email Spoofing

**Attack**: Attacker sends email claiming to be from your-personal@gmail.com

**Mitigation**:
- Gmail validates SPF/DKIM/DMARC records
- Spoofed emails unlikely to reach inbox
- Use Gmail's "Show original" to verify sender
- Consider adding 2FA to both accounts

### Scenario 2: Compromised Personal Email

**Attack**: Attacker gains access to your personal email account

**Mitigation**:
- Enable 2FA on personal email
- Use strong, unique passwords
- Monitor for unusual login activity
- Revoke Claude App Password if compromised

### Scenario 3: Compromised Dedicated Account

**Attack**: Attacker gains access to claude-tasks@gmail.com

**Impact**:
- Can't send you tasks (doesn't know your personal email)
- Can't access your Mac (needs App Password from .env)
- Can't read task history if using web access

**Mitigation**:
- Enable 2FA on dedicated account
- Monitor login activity
- Rotate App Password
- Use dedicated account ONLY for Claude Mobile

### Scenario 4: Compromised Mac

**Attack**: Attacker gains access to your Mac

**Impact**:
- Can read `.env` file with App Password
- Can read `config.yaml` with allowed senders
- Can access task database

**Mitigation**:
- Use macOS FileVault encryption
- Require password on wake
- Use Touch ID/password for user account
- Regular macOS security updates
- `chmod 600 .env config.yaml` (restrict file permissions)

## Threat Model Summary

### Protected Against:
- ✓ Unauthorized email senders
- ✓ Random people finding your claude-tasks@gmail.com address
- ✓ Accidental task execution from forwarded emails
- ✓ Email spoofing (Gmail's built-in protections)

### NOT Protected Against:
- ✗ Compromised personal email account (they can send tasks as you)
- ✗ Physical access to your Mac (can read .env file)
- ✗ Someone with both your personal email AND Mac access

### Acceptable Risk Level:
This system is designed for **personal use with reasonable security**.

For **production/enterprise use**, consider:
- OAuth2 instead of App Passwords
- Hardware security keys for email accounts
- Encrypted credential storage (macOS Keychain)
- Audit logging with external monitoring
- Network-level restrictions (VPN, firewall rules)

## Configuration Examples

### Maximum Security (Paranoid)

```yaml
email:
  # Dedicated account
  username: "claude-automation-a3f9d@gmail.com"
  from_address: "claude-automation-a3f9d@gmail.com"

  # Only one specific sender
  allowed_senders:
    - "myverifiedemail@protonmail.com"

  # Require subject prefix
  subject_prefix: "EXEC:"
  require_subject_prefix: true

  # Short polling interval for quick detection
  poll_interval: 30
```

### Balanced Security (Recommended)

```yaml
email:
  # Dedicated account
  username: "claude-tasks@gmail.com"
  from_address: "claude-tasks@gmail.com"

  # Your trusted personal emails
  allowed_senders:
    - "you@personal.com"
    - "you@work.com"

  # No prefix required
  subject_prefix: ""
  require_subject_prefix: false

  # Standard polling
  poll_interval: 60
```

### Convenience (Lower Security)

```yaml
email:
  # Use same account for everything (not recommended)
  username: "your-main@gmail.com"
  from_address: "your-main@gmail.com"

  # Multiple senders
  allowed_senders:
    - "you@personal.com"
    - "you@work.com"
    - "family@email.com"

  # Subject prefix to avoid accidental execution
  subject_prefix: "CLAUDE:"
  require_subject_prefix: true
```

## Audit & Compliance

### Logging

All security events are logged:

```bash
tail -f claude_mobile.log
```

Log entries include:
- Sender email address
- Whether sender was authorized
- Task ID and subject
- Execution results

### Reviewing Task History

Check what tasks have been executed:

```bash
python daemon.py --status
```

Or query the database directly:

```bash
sqlite3 claude_tasks.db "SELECT created_at, subject, reply_to, status FROM tasks ORDER BY created_at DESC LIMIT 10;"
```

### Regular Security Checks

**Weekly:**
- Review logs for unauthorized attempts
- Check task history for unexpected tasks

**Monthly:**
- Review allowed_senders list
- Verify 2FA is enabled on all accounts
- Check for unusual login activity on both email accounts

**Annually:**
- Rotate App Passwords
- Review and update security practices
- Consider recreating dedicated account with new address

## Questions?

**Q: Can someone guess my claude-tasks@gmail.com address and send tasks?**
A: No. Even if they find your address, their sender email won't be in `allowed_senders`.

**Q: What if I forward an email to claude-tasks@gmail.com?**
A: Forwarded emails show the forwarder as the sender, so it works if YOU forward it.

**Q: Can I use this for a team?**
A: Yes, add all team members to `allowed_senders`. But consider using a shared team email for better audit trails.

**Q: What if my personal email gets hacked?**
A: Immediately revoke the App Password, remove that sender from `allowed_senders`, and secure your personal email.

**Q: Do I need the subject prefix for security?**
A: No. `allowed_senders` is the primary security mechanism. Subject prefix is optional for convenience.

**Q: Can I use wildcards in allowed_senders?**
A: No, and you shouldn't want to. Only specific email addresses are checked.

**Q: Is this safe enough for production use?**
A: For personal use, yes. For production/enterprise, consider additional hardening (see Threat Model section).
