#!/usr/bin/env python3
"""
Claude Code Hook: Send Email Notification
Sends email when Claude completes a task
"""

import json
import os
import smtplib
import sys
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import yaml

# Add parent directory to path to import oauth2_helper
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from oauth2_helper import create_oauth2_helper


def load_config():
    """Load configuration from config.yaml"""
    # Try to find config file
    config_path = os.environ.get("CLAUDE_CONFIG_PATH")
    if not config_path:
        # Look in project directory
        project_dir = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
        config_path = os.path.join(project_dir, "config.yaml")

    if not os.path.exists(config_path):
        print(f"Warning: Config file not found at {config_path}", file=sys.stderr)
        return None

    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def send_email_notification(task_id, subject, reply_to, config):
    """
    Send email notification that task is complete

    Args:
        task_id: Task ID
        subject: Original task subject
        reply_to: Email to send notification to
        config: Configuration dict
    """
    email_config = config["email"]

    # Get password from environment or config
    password = os.environ.get("CLAUDE_EMAIL_PASSWORD")
    if not password:
        password = email_config.get("password")

    if not password:
        print("Error: No email password found", file=sys.stderr)
        return False

    # Create message
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"✓ Claude Task Complete: {subject}"
    msg["From"] = email_config["from_address"]
    msg["To"] = reply_to

    # Email body
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    text_body = f"""
Claude Code has completed your task!

Task ID: {task_id}
Subject: {subject}
Completed: {timestamp}

To assign a new task, reply to this email with your instructions.
Make sure to include "{email_config.get("subject_prefix", "CLAUDE:")}" in the subject line.

---
Sent by Claude Mobile
"""

    html_body = f"""
<html>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;">
    <h2>✓ Task Complete</h2>
    <p>Claude Code has completed your task!</p>

    <table style="border-collapse: collapse; margin: 20px 0;">
        <tr>
            <td style="padding: 8px; font-weight: bold;">Task ID:</td>
            <td style="padding: 8px;">{task_id}</td>
        </tr>
        <tr>
            <td style="padding: 8px; font-weight: bold;">Subject:</td>
            <td style="padding: 8px;">{subject}</td>
        </tr>
        <tr>
            <td style="padding: 8px; font-weight: bold;">Completed:</td>
            <td style="padding: 8px;">{timestamp}</td>
        </tr>
    </table>

    <hr style="border: none; border-top: 1px solid #ccc; margin: 20px 0;">

    <p style="color: #666; font-size: 0.9em;">
        To assign a new task, reply to this email with your instructions.<br>
        Make sure to include "<strong>{email_config.get("subject_prefix", "CLAUDE:")}</strong>" in the subject line.
    </p>

    <p style="color: #999; font-size: 0.8em; margin-top: 30px;">
        Sent by Claude Mobile
    </p>
</body>
</html>
"""

    # Attach both versions
    msg.attach(MIMEText(text_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    # Send email
    try:
        with smtplib.SMTP(email_config["smtp_server"], email_config["smtp_port"]) as server:
            server.starttls()

            # Check if using OAuth2 or password
            use_oauth2 = email_config.get("use_oauth2", True)

            if use_oauth2:
                # OAuth2 authentication
                print("Authenticating SMTP with OAuth2...", file=sys.stderr)
                credentials_path = email_config.get("oauth2_credentials_path", "credentials.json")
                token_path = email_config.get("oauth2_token_path", "token.json")
                oauth2_helper = create_oauth2_helper(credentials_path, token_path)

                # Get auth string
                auth_string = oauth2_helper.get_smtp_auth_string(email_config["username"])

                # SMTP OAuth2 authentication
                # Use AUTH XOAUTH2 with base64-encoded string
                server.docmd("AUTH", "XOAUTH2 " + auth_string)
            else:
                # Legacy password authentication
                print("Authenticating SMTP with password...", file=sys.stderr)
                server.login(email_config["username"], password)

            server.send_message(msg)

        print(f"Sent notification email to {reply_to}", file=sys.stderr)
        return True

    except Exception as e:
        print(f"Error sending email: {e}", file=sys.stderr)
        return False


def main():
    """Main hook entry point"""
    # Read hook input from stdin (provided by Claude Code)
    try:
        hook_input = json.load(sys.stdin)
    except json.JSONDecodeError:
        print("Error: Invalid JSON input", file=sys.stderr)
        sys.exit(2)

    # Get task information from environment variables (set by claude_runner.py)
    task_id = os.environ.get("CLAUDE_TASK_ID", "unknown")
    subject = os.environ.get("CLAUDE_TASK_SUBJECT", "Untitled Task")
    reply_to = os.environ.get("CLAUDE_TASK_REPLY_TO")

    # If no reply_to, this is not a mobile task, skip notification
    if not reply_to:
        print("Not a mobile task, skipping notification", file=sys.stderr)
        sys.exit(0)

    # Load configuration
    config = load_config()
    if not config:
        print("Error: Could not load configuration", file=sys.stderr)
        sys.exit(2)

    # Send notification
    success = send_email_notification(task_id, subject, reply_to, config)

    # Exit with appropriate code
    sys.exit(0 if success else 2)


if __name__ == "__main__":
    main()
