#!/usr/bin/env python3
"""
Claude Code Hook: Send Email Notification
Sends email when Claude completes a task
"""

import json
import logging
import os
import smtplib
import sqlite3
import sys
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import yaml

# Setup file logging for hook debugging
_script_dir = os.path.dirname(os.path.abspath(__file__))
_project_dir = os.path.dirname(_script_dir)
_log_path = os.path.join(_project_dir, "hook.log")
logging.basicConfig(
    filename=_log_path,
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
log = logging.getLogger("send_email_hook")

# Add parent directory to path to import oauth2_helper
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from oauth2_helper import create_oauth2_helper


def get_task_result(task_id: str, config: dict) -> str:
    """Get the task result from the database"""
    try:
        db_path = config.get("database", {}).get("path", "./claude_tasks.db")
        # Resolve relative path from project dir
        if not os.path.isabs(db_path):
            db_path = os.path.join(_project_dir, db_path)

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT result FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        conn.close()

        if row and row[0]:
            return row[0]
        return "(No result available)"
    except Exception as e:
        log.warning(f"Could not fetch task result: {e}")
        return "(Could not fetch result)"


def load_config():
    """Load configuration from config.yaml"""
    # Try to find config file
    config_path = os.environ.get("CLAUDE_CONFIG_PATH")
    if not config_path:
        # Look relative to this script's directory (parent = claude-email project root)
        script_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(os.path.dirname(script_dir), "config.yaml")

    if not os.path.exists(config_path):
        log.warning(f"Config file not found at {config_path}")
        return None

    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def send_email_notification(task_id, subject, reply_to, config, result: str = ""):
    """
    Send email notification that task is complete

    Args:
        task_id: Task ID
        subject: Original task subject
        reply_to: Email to send notification to
        config: Configuration dict
        result: Claude's response/result
    """
    email_config = config["email"]

    # Check if using OAuth2 or password auth
    use_oauth2 = email_config.get("use_oauth2", True)

    # Get password from environment or config (only needed if not using OAuth2)
    password = None
    if not use_oauth2:
        password = os.environ.get("CLAUDE_EMAIL_PASSWORD")
        if not password:
            password = email_config.get("password")
        if not password:
            log.error("No email password found (required when use_oauth2 is false)")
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

--- Result ---
{result}
--------------

To assign a new task, reply to this email with your instructions.

---
Sent by Claude Email
"""

    # Escape HTML in result and convert newlines to <br>
    import html
    result_html = html.escape(result).replace("\n", "<br>")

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

    <h3>Result</h3>
    <div style="background: #f5f5f5; padding: 15px; border-radius: 5px; white-space: pre-wrap; font-family: monospace;">
{result_html}
    </div>

    <hr style="border: none; border-top: 1px solid #ccc; margin: 20px 0;">

    <p style="color: #666; font-size: 0.9em;">
        To assign a new task, reply to this email with your instructions.
    </p>

    <p style="color: #999; font-size: 0.8em; margin-top: 30px;">
        Sent by Claude Email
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

            if use_oauth2:
                # OAuth2 authentication
                log.info("Authenticating SMTP with OAuth2...")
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
                log.info("Authenticating SMTP with password...")
                server.login(email_config["username"], password)

            server.send_message(msg)

        log.info(f"Sent notification email to {reply_to}")
        return True

    except Exception as e:
        log.error(f"Error sending email: {e}", exc_info=True)
        return False


def main():
    """Main hook entry point"""
    log.info("Hook invoked")

    # Check if email notifications are explicitly enabled
    send_notifications = os.environ.get("CLAUDE_SEND_EMAIL_NOTIFICATIONS", "").lower() == "true"

    if not send_notifications:
        log.debug("Email notifications disabled, skipping")
        sys.exit(0)

    # Get task information from environment variables FIRST (set by claude_runner.py)
    task_id = os.environ.get("CLAUDE_TASK_ID", "unknown")
    subject = os.environ.get("CLAUDE_TASK_SUBJECT", "Untitled Task")
    reply_to = os.environ.get("CLAUDE_TASK_REPLY_TO")

    # If no reply_to, this is not a mobile task, skip notification
    # Exit immediately without even reading stdin or loading config
    if not reply_to:
        log.debug("No CLAUDE_TASK_REPLY_TO set, skipping notification")
        sys.exit(0)

    # Read hook input from stdin (provided by Claude Code)
    try:
        hook_input = json.load(sys.stdin)
        log.debug(f"Hook input keys: {list(hook_input.keys())}")
        log.debug(f"Hook input: {json.dumps(hook_input)[:1000]}")
    except json.JSONDecodeError:
        log.error("Invalid JSON input on stdin")
        sys.exit(0)

    # Load configuration
    config = load_config()
    if not config:
        log.error("Could not load configuration")
        sys.exit(0)

    # Try to get result from transcript file
    result = ""
    transcript_path = hook_input.get("transcript_path")
    if transcript_path and os.path.exists(transcript_path):
        try:
            # Read JSONL transcript file and find last assistant message
            with open(transcript_path, "r") as f:
                for line in f:
                    try:
                        entry = json.loads(line)
                        if entry.get("type") == "assistant":
                            msg = entry.get("message", {})
                            content = msg.get("content", [])
                            if isinstance(content, list):
                                text_parts = [c.get("text", "") for c in content if c.get("type") == "text"]
                                if text_parts:
                                    result = "\n".join(text_parts)
                            elif isinstance(content, str):
                                result = content
                    except json.JSONDecodeError:
                        continue
            log.debug(f"Got result from transcript: {result[:200]}..." if len(result) > 200 else f"Got result from transcript: {result}")
        except Exception as e:
            log.warning(f"Failed to read transcript: {e}")

    # Fall back to database if no transcript result
    if not result:
        result = get_task_result(task_id, config)
        log.debug(f"Got result from database: {result[:200]}..." if len(result) > 200 else f"Got result from database: {result}")

    # Send notification
    success = send_email_notification(task_id, subject, reply_to, config, result)

    # Always exit 0 to avoid Claude Code interpreting hook failure as feedback,
    # which causes an infinite stop-hook loop
    sys.exit(0)


if __name__ == "__main__":
    main()
