# iOS Shortcuts Guide

Create quick shortcuts on your iPhone to send tasks to Claude with a single tap.

## Simple "Send to Claude" Shortcut

This basic shortcut lets you quickly compose and send a task to Claude.

### Steps to Create:

1. Open the **Shortcuts** app on your iPhone
2. Tap **+** to create a new shortcut
3. Add the following actions:

#### Action 1: Ask for Input
- Search for "Ask for Input"
- Prompt: `What should Claude do?`
- Input Type: Text
- Default Answer: (leave empty)

#### Action 2: Send Email
- Search for "Send Email"
- **To**: `claude-tasks@gmail.com` (your dedicated account)
- **Subject**: `[Provided Input]`
  - Tap "Provided Input" to insert the variable from step 1
  - No "CLAUDE:" prefix needed - sender authentication handles security!
- **Message**: `[Provided Input]`
  - Use the same variable
- Account: Your personal email account (must be in `allowed_senders`)

4. Name the shortcut: **"Send to Claude"**
5. Choose an icon (e.g., robot, envelope, or automation icon)
6. Tap **Done**

### Usage:

1. Open Shortcuts app or use widget
2. Tap "Send to Claude"
3. Enter your task (e.g., "Run tests and fix any failures")
4. Tap "Done"
5. Email is sent automatically!

### Add to Home Screen:

1. Long-press the shortcut in Shortcuts app
2. Select "Share"
3. Select "Add to Home Screen"
4. Customize the icon and name
5. Now you can tap it from your home screen!

---

## Advanced: Quick Task Shortcuts

Create multiple shortcuts for common tasks.

### Example: "Run Tests" Shortcut

1. Create new shortcut
2. Add **Send Email** action:
   - To: `claude-tasks@gmail.com`
   - Subject: `Run all tests`
   - Message: `Please run all tests in the project and report any failures. If tests fail, fix the issues and run again until all tests pass.`
3. Name it "Run Tests"

### Example: "Check Status" Shortcut

1. Create new shortcut
2. Add **Send Email** action:
   - To: `claude-tasks@gmail.com`
   - Subject: `Check project status`
   - Message: `Please run git status and let me know if there are any uncommitted changes or issues.`
3. Name it "Git Status"

### Example: "Fix Linting" Shortcut

1. Create new shortcut
2. Add **Send Email** action:
   - To: `claude-tasks@gmail.com`
   - Subject: `Fix linting errors`
   - Message: `Please run the linter and fix all linting errors in the project.`
3. Name it "Fix Linting"

---

## Advanced: Template-Based Shortcut

This shortcut lets you choose from predefined tasks or enter a custom one.

### Steps:

1. Create new shortcut
2. Add **Choose from Menu** action

#### Menu Options:

**Option 1: Run Tests**
- Add Send Email:
  - To: `claude-tasks@gmail.com`
  - Subject: `Run tests`
  - Message: `Run all tests and fix failures`

**Option 2: Git Status**
- Add Send Email:
  - To: `claude-tasks@gmail.com`
  - Subject: `Git status`
  - Message: `Check git status and report changes`

**Option 3: Fix Errors**
- Add Send Email:
  - To: `claude-tasks@gmail.com`
  - Subject: `Fix errors`
  - Message: `Fix any linting or type errors`

**Option 4: Custom Task**
- Add Ask for Input:
  - Prompt: `What should Claude do?`
- Add Send Email:
  - To: `claude-tasks@gmail.com`
  - Subject: `[Provided Input]`
  - Message: `[Provided Input]`

3. Name it "Claude Tasks"

---

## Shortcuts with File Context

Send specific files or screenshots to give Claude more context.

### Example: "Debug This File" Shortcut

1. Create new shortcut
2. Add **Ask for Input**:
   - Prompt: `What file and issue?`
   - Input Type: Text
3. Add **Take Photo** or **Select Photos**:
   - Optional: attach screenshot of code/error
4. Add **Send Email**:
   - To: `claude-tasks@gmail.com`
   - Subject: `Debug issue`
   - Message: `[Provided Input]`
   - Attach: Photos (if added above)

---

## Widget Setup

Add shortcuts to your home screen widget for even faster access:

1. Long-press on home screen → Add Widget
2. Search for "Shortcuts"
3. Choose widget size (small = 4 shortcuts, medium = 8, large = 16)
4. Long-press widget → Edit Widget
5. Select your Claude shortcuts
6. Done!

Now you can send tasks with a single tap from your home screen.

---

## Siri Integration

All shortcuts can be activated with Siri:

- "Hey Siri, Send to Claude"
- "Hey Siri, Run Tests" (if you named the shortcut "Run Tests")
- "Hey Siri, Claude Tasks" (for menu-based shortcut)

Siri will guide you through the prompts.

---

## Automation Examples

### Auto-notify Claude when you leave work

1. Open Shortcuts app → Automation tab
2. Create Personal Automation → Leave Location
3. Choose your workplace location
4. Add **Send Email**:
   - To: `claude-tasks@gmail.com`
   - Subject: `End of day summary`
   - Message: `Please provide a summary of work done today, including commits and changes.`
5. Disable "Ask Before Running"

### Daily test run at specific time

1. Create Personal Automation → Time of Day
2. Set time (e.g., 9:00 AM)
3. Add **Send Email**:
   - To: `claude-tasks@gmail.com`
   - Subject: `Morning test run`
   - Message: `Run all tests and report status`

---

## Tips & Tricks

### Pre-fill with Context

Add common context to your shortcuts:

```
Subject: [Task]
Message:
Project: /Users/mkornfield/dev/my-project
Branch: main

[Task details here]
```

### Use Templates

Store common task formats:

```
Subject: Fix [component] issue

Message:
Please investigate and fix the following issue:
- Component: [component name]
- Issue: [description]
- Expected behavior: [what should happen]
- Actual behavior: [what's happening]
```

### Multiple Recipients

Add your dedicated account as a contact group to quickly access it:

1. Contacts app → Create new contact
2. Name: "Claude Tasks"
3. Email: `claude-tasks@gmail.com`
4. Add custom label: "Work" or "Automation"

### Share Shortcuts

Export and share shortcuts with teammates:

1. Open shortcut → Share button
2. Choose "Copy iCloud Link"
3. Share link with team
4. They can import and customize

---

## Troubleshooting

**Shortcut not sending email:**
- Check you're connected to internet
- Verify email account is configured in Settings → Mail
- Check "claude-tasks@gmail.com" is spelled correctly

**Email not being processed:**
- Make sure you're sending from your personal email (the one in `allowed_senders`)
- Check daemon logs for "unauthorized sender" warnings
- Verify your personal email is configured in config.yaml

**Email sending from wrong account:**
- In Send Email action, tap "Account" and select your personal email (must be in `allowed_senders`)
- Or leave blank to use default account

**Shortcut asking for permission:**
- First time using "Send Email" action, iOS asks permission
- Tap "Allow" to grant access
- Can be changed later in Settings → Shortcuts

---

## Example Shortcuts to Import

Here are some ready-to-use shortcut configurations:

### Basic "Send to Claude"
```
1. Ask for Input: "What should Claude do?"
2. Send Email:
   - To: claude-tasks@gmail.com
   - Subject: [Provided Input]
   - Message: [Provided Input]
   - Account: Your personal email (must be in allowed_senders)
```

### Quick "Fix Build"
```
1. Send Email:
   - To: claude-tasks@gmail.com
   - Subject: Fix build errors
   - Message: Please run the build, fix any errors, and try again until the build succeeds.
   - Account: Your personal email
```

### "Morning Sync"
```
1. Send Email:
   - To: claude-tasks@gmail.com
   - Subject: Morning sync
   - Message: Please pull latest changes, run tests, and report status.
   - Account: Your personal email
```

---

## Next Steps

1. **Start simple**: Create the basic "Send to Claude" shortcut first
2. **Add to home screen**: Make it easily accessible
3. **Test it**: Send a simple task to verify it works
4. **Expand**: Create shortcuts for your common tasks
5. **Automate**: Set up automations for recurring tasks

Happy automating!
