"""
Email Monitor for Claude Email
Monitors IMAP inbox for task emails and adds them to queue
"""

import email
import imaplib
import logging
import os
import time
from email.header import decode_header
from email.utils import parseaddr
from typing import Dict, List

from oauth2_helper import create_oauth2_helper


class EmailMonitor:
    """Monitors email inbox for Claude tasks"""

    def __init__(self, config: Dict, task_queue):
        """
        Initialize email monitor

        Args:
            config: Email configuration dict
            task_queue: TaskQueue instance
        """
        self.config = config
        self.task_queue = task_queue
        self.logger = logging.getLogger(__name__)
        self.imap = None
        self.use_oauth2 = config.get("use_oauth2", True)  # Default to OAuth2
        self.oauth2_helper = None

        if self.use_oauth2:
            # Initialize OAuth2 helper
            credentials_path = config.get("oauth2_credentials_path", "credentials.json")
            token_path = config.get("oauth2_token_path", "token.json")
            self.oauth2_helper = create_oauth2_helper(credentials_path, token_path)

    def connect(self):
        """Connect to IMAP server using OAuth2 or password"""
        try:
            self.logger.info(f"Connecting to IMAP server {self.config['imap_server']}...")
            self.imap = imaplib.IMAP4_SSL(self.config["imap_server"], self.config["imap_port"])

            if self.use_oauth2:
                # OAuth2 authentication
                self.logger.info("Authenticating with OAuth2...")
                creds = self.oauth2_helper.get_credentials()
                user = self.config["username"]
                # Build raw XOAUTH2 string (imaplib will base64 encode it)
                auth_string = f"user={user}\x01auth=Bearer {creds.token}\x01\x01"
                self.imap.authenticate("XOAUTH2", lambda x: auth_string.encode())
                self.logger.info("Successfully authenticated with OAuth2")
            else:
                # Legacy password authentication
                self.logger.info("Authenticating with password...")
                password = self.config.get("password") or os.environ.get("CLAUDE_EMAIL_PASSWORD")
                if not password:
                    raise ValueError("No password configured for legacy auth")
                self.imap.login(self.config["username"], password)
                self.logger.info("Successfully authenticated with password")

            self.logger.info("Successfully connected to IMAP server")
            return True
        except Exception as e:
            self.logger.error(f"Failed to connect to IMAP: {e}")
            if self.use_oauth2:
                self.logger.error(
                    "OAuth2 authentication failed. Run 'python oauth2_helper.py' to re-authenticate."
                )
            return False

    def disconnect(self):
        """Disconnect from IMAP server"""
        if self.imap:
            try:
                self.imap.close()
                self.imap.logout()
            except:
                pass
            self.imap = None

    def _decode_header(self, header_value):
        """Decode email header"""
        if not header_value:
            return ""

        decoded_parts = decode_header(header_value)
        result = []

        for content, encoding in decoded_parts:
            if isinstance(content, bytes):
                try:
                    result.append(content.decode(encoding or "utf-8", errors="replace"))
                except:
                    result.append(content.decode("utf-8", errors="replace"))
            else:
                result.append(str(content))

        return "".join(result)

    def _extract_email_body(self, msg) -> str:
        """Extract plain text body from email message"""
        body = ""

        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition", ""))

                # Skip attachments
                if "attachment" in content_disposition:
                    continue

                # Get plain text parts
                if content_type == "text/plain":
                    try:
                        payload = part.get_payload(decode=True)
                        charset = part.get_content_charset() or "utf-8"
                        body = payload.decode(charset, errors="replace")
                        break
                    except Exception as e:
                        self.logger.warning(f"Failed to decode email part: {e}")
        else:
            # Not multipart
            try:
                payload = msg.get_payload(decode=True)
                charset = msg.get_content_charset() or "utf-8"
                body = payload.decode(charset, errors="replace")
            except Exception as e:
                self.logger.warning(f"Failed to decode email body: {e}")

        return body.strip()

    def _extract_email_address(self, from_header: str) -> str:
        """
        Extract clean email address from From header
        Handles formats like: "Name <email@example.com>" or "email@example.com"
        """
        _, email_addr = parseaddr(from_header)
        return email_addr.lower().strip()

    def _is_sender_allowed(self, from_addr: str) -> bool:
        """
        Check if sender is in allowed list

        Args:
            from_addr: Email address from From header

        Returns:
            True if sender is allowed
        """
        allowed_senders = self.config.get("allowed_senders", [])

        # If no allowed senders configured, fall back to subject prefix filtering
        if not allowed_senders:
            return True

        # Extract clean email address
        sender_email = self._extract_email_address(from_addr)

        # Check if sender is in allowed list (case-insensitive)
        return sender_email in [s.lower().strip() for s in allowed_senders]

    def check_for_tasks(self) -> List[Dict]:
        """
        Check inbox for new task emails from trusted senders

        Returns:
            List of new tasks added to queue
        """
        new_tasks = []

        try:
            # Select inbox
            status, _ = self.imap.select(self.config.get("inbox_folder", "INBOX"))
            if status != "OK":
                self.logger.error("Failed to select inbox")
                return new_tasks

            # Get configuration
            allowed_senders = self.config.get("allowed_senders", [])
            subject_prefix = self.config.get("subject_prefix", "")
            require_subject_prefix = self.config.get("require_subject_prefix", False)

            # Search for all unread emails
            # We'll filter by sender after fetching
            search_criteria = "(UNSEEN)"

            # If subject prefix is required and configured, add to search
            if require_subject_prefix and subject_prefix:
                search_criteria = f'(UNSEEN SUBJECT "{subject_prefix}")'

            status, message_ids = self.imap.search(None, search_criteria)
            if status != "OK":
                self.logger.warning("No new emails found")
                return new_tasks

            # Process each email
            for msg_id in message_ids[0].split():
                try:
                    # Fetch email
                    status, msg_data = self.imap.fetch(msg_id, "(RFC822)")
                    if status != "OK":
                        continue

                    # Parse email
                    raw_email = msg_data[0][1]
                    msg = email.message_from_bytes(raw_email)

                    # Extract fields
                    subject = self._decode_header(msg.get("Subject", ""))
                    from_addr = self._decode_header(msg.get("From", ""))
                    message_id = msg.get("Message-ID", msg_id.decode())
                    body = self._extract_email_body(msg)

                    # Check if sender is allowed
                    if not self._is_sender_allowed(from_addr):
                        sender_email = self._extract_email_address(from_addr)
                        self.logger.warning(
                            f"Email from unauthorized sender {sender_email}, skipping. "
                            f"Add to allowed_senders in config.yaml to process."
                        )
                        # Don't mark as read so user can review
                        continue

                    # Check if already processed
                    if self.task_queue.email_already_processed(message_id):
                        self.logger.info(f"Email {message_id} already processed, skipping")
                        # Mark as read anyway
                        self.imap.store(msg_id, "+FLAGS", "\\Seen")
                        continue

                    # Check subject prefix if required
                    if require_subject_prefix and subject_prefix:
                        if not subject.startswith(subject_prefix):
                            self.logger.info(
                                f"Email from {from_addr} missing '{subject_prefix}' prefix, skipping"
                            )
                            continue

                    # Use body as prompt
                    prompt = body
                    if not prompt:
                        self.logger.warning(f"Empty email body for {message_id}, skipping")
                        self.imap.store(msg_id, "+FLAGS", "\\Seen")
                        continue

                    # Add to queue
                    sender_email = self._extract_email_address(from_addr)
                    self.logger.info(f"New task from {sender_email}: {subject}")
                    task_id = self.task_queue.add_task(
                        email_id=message_id, subject=subject, prompt=prompt, reply_to=sender_email
                    )

                    new_tasks.append({"task_id": task_id, "subject": subject, "from": sender_email})

                    # Mark as read
                    self.imap.store(msg_id, "+FLAGS", "\\Seen")

                except Exception as e:
                    self.logger.error(f"Error processing email {msg_id}: {e}")
                    continue

        except Exception as e:
            self.logger.error(f"Error checking for tasks: {e}")
            # Try to reconnect on next iteration
            self.disconnect()

        return new_tasks

    def monitor_loop(self, poll_interval: int = 60):
        """
        Main monitoring loop

        Args:
            poll_interval: Seconds between inbox checks
        """
        self.logger.info(f"Starting email monitor (poll interval: {poll_interval}s)")

        while True:
            try:
                # Connect if not connected
                if not self.imap:
                    if not self.connect():
                        self.logger.warning("Failed to connect, retrying in 30s...")
                        time.sleep(30)
                        continue

                # Check for new tasks
                new_tasks = self.check_for_tasks()
                if new_tasks:
                    self.logger.info(f"Added {len(new_tasks)} new task(s) to queue")

                # Wait before next check
                time.sleep(poll_interval)

            except KeyboardInterrupt:
                self.logger.info("Shutting down email monitor...")
                break
            except Exception as e:
                self.logger.error(f"Error in monitor loop: {e}")
                self.disconnect()
                time.sleep(30)

        self.disconnect()
