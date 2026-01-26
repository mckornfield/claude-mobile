# OAuth2 Setup Guide

This guide walks you through setting up OAuth2 authentication for Gmail instead of using App Passwords.

## Why OAuth2?

**OAuth2 is better than App Passwords:**
- ✅ More secure (scoped permissions, time-limited tokens)
- ✅ Better audit trail
- ✅ Modern standard (App Passwords are legacy)
- ✅ Easier to revoke individual apps
- ✅ Google's recommended approach

## Quick Overview

The process has 3 main steps:
1. **Create Google Cloud Project** (one-time, 5 min)
2. **Download credentials** (one-time, 2 min)
3. **Authorize the app** (one-time, 1 min)

After initial setup, tokens refresh automatically forever!

---

## Step 1: Create Google Cloud Project

### 1.1: Go to Google Cloud Console

Visit: https://console.cloud.google.com/

### 1.2: Create a New Project

1. Click the project dropdown (top left, near "Google Cloud")
2. Click **"New Project"**
3. Project name: `claude-mobile` (or whatever you want)
4. Click **"Create"**
5. Wait a few seconds for project creation

### 1.3: Select Your Project

1. Click the project dropdown again
2. Select your newly created project (`claude-mobile`)

---

## Step 2: Enable Gmail API

### 2.1: Enable the API

1. In the search bar at the top, type: **"Gmail API"**
2. Click on **"Gmail API"** from the results
3. Click the blue **"Enable"** button
4. Wait for it to enable (takes a few seconds)

---

## Step 3: Configure OAuth Consent Screen

This is what users see when authorizing the app (in this case, just you).

### 3.1: Go to OAuth Consent Screen

1. In the left sidebar, click **"OAuth consent screen"**
   - Or search for "OAuth consent screen" in the top search bar

### 3.2: Choose User Type

- Select **"External"** (even though it's just for you)
- Click **"Create"**

### 3.3: Fill in App Information

**App information:**
- App name: `Claude Mobile`
- User support email: Your email address (your-email@gmail.com)
- App logo: (optional, skip)

**Developer contact information:**
- Email addresses: Your email address

Click **"Save and Continue"**

### 3.4: Scopes

1. Click **"Add or Remove Scopes"**
2. In the filter box, search for: `gmail`
3. Select these scopes:
   - ✅ `.../auth/gmail.readonly` - View your email messages and settings
   - ✅ `.../auth/gmail.send` - Send email on your behalf
   - ✅ `.../auth/gmail.modify` - Read, compose and send emails

   **OR** just select:
   - ✅ `https://mail.google.com/` (Full Gmail access - simplest)

4. Click **"Update"**
5. Click **"Save and Continue"**

### 3.5: Test Users

1. Click **"Add Users"**
2. Add your Gmail address (e.g., `your-personal@gmail.com`)
   - This is the account you'll use to authorize the app
3. Click **"Add"**
4. Click **"Save and Continue"**

### 3.6: Summary

- Review the summary
- Click **"Back to Dashboard"**

---

## Step 4: Create OAuth2 Credentials

### 4.1: Go to Credentials

1. In the left sidebar, click **"Credentials"**
   - Or search for "Credentials" in the top search bar

### 4.2: Create OAuth Client ID

1. Click **"+ Create Credentials"** (top of page)
2. Select **"OAuth client ID"**

### 4.3: Configure Client

1. Application type: **Desktop app**
2. Name: `Claude Mobile Desktop`
3. Click **"Create"**

### 4.4: Download Credentials

1. A dialog appears: "OAuth client created"
2. Click **"Download JSON"**
3. Save the file

### 4.5: Rename and Place File

1. Rename the downloaded file to: **`credentials.json`**
2. Move it to your project directory:
   ```bash
   mv ~/Downloads/client_secret_*.json /Users/mkornfield/dev/claude-mobile/credentials.json
   ```

**Important**: Never commit `credentials.json` to git! It's already in `.gitignore`.

---

## Step 5: Authorize the Application

Now that you have `credentials.json`, authorize the app to access your Gmail.

### 5.1: Run OAuth2 Helper

```bash
cd /Users/mkornfield/dev/claude-mobile
python oauth2_helper.py your-email@gmail.com
```

Replace `your-email@gmail.com` with your dedicated Claude account email.

### 5.2: Authorize in Browser

1. A browser window opens automatically
2. You'll see: "Google hasn't verified this app"
   - This is normal! It's your own app
   - Click **"Advanced"**
   - Click **"Go to Claude Mobile (unsafe)"** (it's safe, it's your app!)

3. Sign in with your Gmail account (if not already signed in)

4. You'll see permission requests:
   - "Claude Mobile wants to access your Google Account"
   - Shows the scopes you selected
   - Click **"Allow"** (or **"Continue"**)

5. You'll see: "The authentication flow has completed"
   - Close the browser tab

### 5.3: Verify Token Created

Back in your terminal, you should see:
```
OAuth2 token saved to token.json
✓ OAuth2 authentication successful!
```

Check that `token.json` was created:
```bash
ls -la token.json
```

**Important**: Never commit `token.json` to git! It's already in `.gitignore`.

---

## Step 6: Test the Setup

### 6.1: Verify Configuration

Update your `config.yaml`:

```yaml
email:
  username: "claude-tasks@gmail.com"
  use_oauth2: true
  oauth2_credentials_path: "credentials.json"
  oauth2_token_path: "token.json"
```

### 6.2: Test Connection

Run the daemon:
```bash
python daemon.py
```

You should see:
```
Connecting to IMAP server imap.gmail.com...
Authenticating with OAuth2...
Successfully authenticated with OAuth2
Successfully connected to IMAP server
```

**Success!** 🎉

---

## Token Management

### Token Lifecycle

- **Access tokens** expire after 1 hour
- **Refresh tokens** last indefinitely (until revoked)
- The system automatically refreshes expired tokens
- You only need to authorize once (unless you revoke)

### When to Re-Authorize

You'll need to re-authorize if:
- You delete `token.json`
- You revoke app access in Google Account settings
- You change OAuth2 scopes

### Revoking Access

**Option 1: Delete token file**
```bash
rm token.json
```

**Option 2: Revoke in Google Account**
1. Go to https://myaccount.google.com/permissions
2. Find "Claude Mobile"
3. Click **"Remove Access"**

**Option 3: Use helper script**
```bash
python -c "from oauth2_helper import create_oauth2_helper; create_oauth2_helper().revoke_token()"
```

---

## Troubleshooting

### "credentials.json not found"

**Problem**: The OAuth2 credentials file doesn't exist.

**Solution**:
1. Make sure you downloaded `credentials.json` from Google Cloud Console
2. Place it in the project root: `/Users/mkornfield/dev/claude-mobile/credentials.json`
3. Check the path in `config.yaml` matches

### "OAuth2 authentication failed"

**Problem**: Token is invalid or expired and can't refresh.

**Solution**:
```bash
# Delete old token and re-authorize
rm token.json
python oauth2_helper.py your-email@gmail.com
```

### "This app isn't verified"

**Problem**: Google shows a warning when authorizing.

**Why**: You haven't gone through Google's verification process (not needed for personal use).

**Solution**:
1. Click **"Advanced"**
2. Click **"Go to Claude Mobile (unsafe)"**
3. This is safe - it's your own app!

### "Access blocked: This app's request is invalid"

**Problem**: OAuth consent screen not configured properly.

**Solution**:
1. Go back to Google Cloud Console
2. OAuth consent screen → Add your email as a test user
3. Make sure Gmail API is enabled
4. Try again

### "Invalid grant: Token has been expired or revoked"

**Problem**: Token was revoked or corrupted.

**Solution**:
```bash
rm token.json
python oauth2_helper.py your-email@gmail.com
```

### Token keeps expiring

**Problem**: Refresh token not working.

**Solution**:
1. Delete both files:
   ```bash
   rm credentials.json token.json
   ```
2. Re-download `credentials.json` from Google Cloud Console
3. Re-authorize:
   ```bash
   python oauth2_helper.py your-email@gmail.com
   ```

---

## Security Best Practices

### Protect Your Credentials

1. **Never commit to git**:
   - `credentials.json` contains your OAuth2 client secret
   - `token.json` contains your access/refresh tokens
   - Both are in `.gitignore` already

2. **Secure file permissions**:
   ```bash
   chmod 600 credentials.json token.json
   ```

3. **Don't share**:
   - Don't share these files with anyone
   - Don't post them in issues/discussions

### Revoke If Compromised

If `credentials.json` or `token.json` are compromised:

1. **Revoke the OAuth client**:
   - Go to Google Cloud Console → Credentials
   - Delete the OAuth client ID
   - Create a new one
   - Download new `credentials.json`

2. **Revoke app access**:
   - https://myaccount.google.com/permissions
   - Remove "Claude Mobile"

3. **Re-authorize**:
   ```bash
   rm token.json
   python oauth2_helper.py your-email@gmail.com
   ```

### Scope Minimization

The default scope is `https://mail.google.com/` (full Gmail access).

For more restrictive access, edit `oauth2_helper.py` and change:

```python
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',  # Read only
    'https://www.googleapis.com/auth/gmail.send',      # Send only
]
```

Then re-authorize to apply new scopes.

---

## Comparison: OAuth2 vs App Password

| Feature | OAuth2 | App Password |
|---------|--------|-------------|
| Security | ✅ Excellent (scoped, time-limited) | ⚠️ Good (full access) |
| Setup | 🛠️ 10 minutes (one-time) | ⚡ 2 minutes |
| Maintenance | ✅ Auto-refresh forever | ✅ No maintenance |
| Revocation | ✅ Easy (per-app) | ⚠️ Revoke all apps |
| Audit trail | ✅ Yes | ❌ No |
| Google recommendation | ✅ Recommended | ⚠️ Legacy |
| Future-proof | ✅ Yes | ❌ Being phased out |

**Recommendation**: Use OAuth2! The initial setup is worth it.

---

## Next Steps

✅ OAuth2 is now set up!

1. **Update documentation**: `.env.example` no longer needs password
2. **Test sending emails**: Send a task from your phone
3. **Verify notifications**: Check you receive completion emails
4. **Set up as service**: See README.md for running as background service

---

## FAQ

**Q: Do I need to do this for each person on my team?**
A: No. Each person needs their own `credentials.json` and `token.json`. They should follow this guide themselves.

**Q: Can I use the same credentials.json for multiple machines?**
A: Yes, but each machine will need its own `token.json` (created by authorizing on that machine).

**Q: What if I want to switch from App Password to OAuth2?**
A: Just update `config.yaml` to `use_oauth2: true`, follow this guide, and delete the old password from `.env`.

**Q: Can I still use App Passwords?**
A: Yes, set `use_oauth2: false` in `config.yaml`. But OAuth2 is recommended!

**Q: How do I know my token is valid?**
A: Run `python oauth2_helper.py` - it will tell you if the token is valid or needs refresh.

**Q: What happens if Google revokes my token?**
A: The system will detect the invalid token and you'll need to re-authorize (run `python oauth2_helper.py` again).

---

**All set!** Your Claude Mobile now uses modern OAuth2 authentication. 🎉
