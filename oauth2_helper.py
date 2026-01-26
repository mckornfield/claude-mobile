"""
OAuth2 Authentication Helper for Gmail
Handles OAuth2 token management for IMAP and SMTP
"""

import base64
import os
from pathlib import Path
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# Gmail OAuth2 scopes
SCOPES = [
    "https://mail.google.com/",  # Full Gmail access (IMAP + SMTP)
]

# Alternative: More restrictive scopes (if you only need IMAP read/send)
# SCOPES = [
#     'https://www.googleapis.com/auth/gmail.modify',  # Read/write IMAP
#     'https://www.googleapis.com/auth/gmail.send',     # Send email
# ]


class OAuth2Helper:
    """Manages OAuth2 tokens for Gmail access"""

    def __init__(self, credentials_path: str = "credentials.json", token_path: str = "token.json"):
        """
        Initialize OAuth2 helper

        Args:
            credentials_path: Path to OAuth2 client credentials from Google Cloud
            token_path: Path to store/load the user's access token
        """
        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path)
        self.creds: Optional[Credentials] = None

    def get_credentials(self) -> Credentials:
        """
        Get valid OAuth2 credentials

        Returns:
            Valid Credentials object

        Raises:
            FileNotFoundError: If credentials.json doesn't exist
        """
        # Load existing token if available
        if self.token_path.exists():
            self.creds = Credentials.from_authorized_user_file(str(self.token_path), SCOPES)

        # If no valid credentials, do OAuth flow
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                # Refresh expired token
                print("Refreshing OAuth2 token...")
                self.creds.refresh(Request())
            else:
                # Run OAuth2 flow to get new token
                if not self.credentials_path.exists():
                    raise FileNotFoundError(
                        f"OAuth2 credentials file not found: {self.credentials_path}\n"
                        f"Please download from Google Cloud Console. "
                        f"See OAUTH2_SETUP.md for instructions."
                    )

                print("\n" + "=" * 60)
                print("OAuth2 Authentication Required")
                print("=" * 60)
                print("A browser window will open for you to authorize this app.")
                print("Please sign in with your Gmail account and grant permissions.")
                print("=" * 60 + "\n")

                flow = InstalledAppFlow.from_client_secrets_file(str(self.credentials_path), SCOPES)
                self.creds = flow.run_local_server(port=0)

            # Save credentials for next run
            self._save_token()

        return self.creds

    def _save_token(self):
        """Save credentials to token file"""
        with open(self.token_path, "w") as f:
            f.write(self.creds.to_json())
        print(f"OAuth2 token saved to {self.token_path}")

    def revoke_token(self):
        """Revoke and delete the current token"""
        if self.token_path.exists():
            self.token_path.unlink()
            print(f"Token deleted: {self.token_path}")
            self.creds = None
        else:
            print("No token file found")

    def get_imap_auth_string(self, user: str) -> str:
        """
        Generate IMAP XOAUTH2 authentication string

        Args:
            user: Email address (e.g., "user@gmail.com")

        Returns:
            Base64-encoded XOAUTH2 auth string
        """
        creds = self.get_credentials()
        auth_string = f"user={user}\x01auth=Bearer {creds.token}\x01\x01"
        return base64.b64encode(auth_string.encode()).decode()

    def get_smtp_auth_string(self, user: str) -> str:
        """
        Generate SMTP XOAUTH2 authentication string

        Args:
            user: Email address (e.g., "user@gmail.com")

        Returns:
            Base64-encoded XOAUTH2 auth string
        """
        # SMTP uses the same format as IMAP
        return self.get_imap_auth_string(user)

    def get_access_token(self) -> str:
        """
        Get current access token

        Returns:
            Access token string
        """
        creds = self.get_credentials()
        return creds.token


def create_oauth2_helper(
    credentials_path: Optional[str] = None, token_path: Optional[str] = None
) -> OAuth2Helper:
    """
    Factory function to create OAuth2Helper with sensible defaults

    Args:
        credentials_path: Path to credentials.json (default: ./credentials.json)
        token_path: Path to token.json (default: ./token.json)

    Returns:
        Configured OAuth2Helper instance
    """
    creds_path = credentials_path or os.environ.get("OAUTH2_CREDENTIALS_PATH", "credentials.json")
    tok_path = token_path or os.environ.get("OAUTH2_TOKEN_PATH", "token.json")

    return OAuth2Helper(credentials_path=creds_path, token_path=tok_path)


if __name__ == "__main__":
    """Test OAuth2 authentication"""
    import sys

    print("OAuth2 Helper - Test Mode")
    print("=" * 60)

    helper = create_oauth2_helper()

    try:
        creds = helper.get_credentials()
        print("\n✓ OAuth2 authentication successful!")
        print(f"Token type: {creds.token}")
        print(f"Token valid: {creds.valid}")
        print(f"Token expires: {creds.expiry}")

        # Test IMAP auth string generation
        if len(sys.argv) > 1:
            email = sys.argv[1]
            auth_str = helper.get_imap_auth_string(email)
            print(f"\nIMAP auth string generated for {email}")
            print(f"Length: {len(auth_str)} chars")
        else:
            print("\nTo test IMAP auth string generation:")
            print("  python oauth2_helper.py your-email@gmail.com")

    except FileNotFoundError as e:
        print(f"\n✗ Error: {e}")
        print("\nPlease set up OAuth2 credentials first.")
        print("See OAUTH2_SETUP.md for instructions.")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Authentication failed: {e}")
        sys.exit(1)
