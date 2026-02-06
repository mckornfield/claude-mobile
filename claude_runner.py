"""
Claude Code Runner for Claude Email
Executes tasks using Claude Code CLI
"""

import logging
import os
import subprocess
from typing import Dict


class ClaudeRunner:
    """Runs Claude Code tasks"""

    def __init__(self, config: Dict):
        """
        Initialize Claude runner

        Args:
            config: Claude configuration dict
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.workspace = config.get("workspace", os.getcwd())
        self.binary_path = config.get("binary_path", "claude")
        self.task_timeout = config.get("task_timeout", 3600)

    def run_task(self, task: Dict) -> tuple[bool, str]:
        """
        Run a Claude task

        Args:
            task: Task dict from queue

        Returns:
            Tuple of (success: bool, output: str)
        """
        task_id = task["id"]
        prompt = task["prompt"]
        subject = task["subject"]

        self.logger.info(f"Running task {task_id}: {subject}")

        try:
            # Prepare environment variables
            env = os.environ.copy()
            env["CLAUDE_TASK_ID"] = str(task_id)
            env["CLAUDE_TASK_SUBJECT"] = subject
            env["CLAUDE_TASK_REPLY_TO"] = task["reply_to"]
            env["CLAUDE_SEND_EMAIL_NOTIFICATIONS"] = "true"

            # Build command - use --print for non-interactive mode
            # Use --dangerously-skip-permissions for automated/headless operation
            # Pass prompt as argument (not stdin)
            cmd = [self.binary_path, "--print", "--dangerously-skip-permissions", "--verbose", "--model", "sonnet", prompt]

            # Run Claude Code
            self.logger.debug(f"Running command: {cmd[0]} {cmd[1]} {cmd[2]} <prompt>")
            self.logger.debug(f"Workspace: {self.workspace}")
            self.logger.debug(f"Prompt: {prompt[:100]}...")

            process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=self.workspace,
                env=env,
                text=True,
            )

            # Wait for completion
            stdout, stderr = process.communicate(timeout=self.task_timeout)

            # Check return code
            if process.returncode == 0:
                self.logger.info(f"Task {task_id} completed successfully")
                if stderr:
                    self.logger.debug(f"Task {task_id} stderr: {stderr}")
                return True, stdout
            else:
                self.logger.error(f"Task {task_id} failed with code {process.returncode}")
                error_output = (
                    f"Exit code: {process.returncode}\n\nStderr:\n{stderr}\n\nStdout:\n{stdout}"
                )
                return False, error_output

        except subprocess.TimeoutExpired:
            self.logger.error(f"Task {task_id} timed out after {self.task_timeout}s")
            process.kill()
            return False, f"Task timed out after {self.task_timeout} seconds"

        except Exception as e:
            self.logger.error(f"Error running task {task_id}: {e}")
            return False, f"Error: {str(e)}"

    def verify_claude_available(self) -> bool:
        """
        Verify Claude Code is available

        Returns:
            True if Claude is available
        """
        try:
            result = subprocess.run(
                [self.binary_path, "--version"], capture_output=True, text=True, timeout=10
            )
            if result.returncode == 0:
                version = result.stdout.strip()
                self.logger.info(f"Claude Code found: {version}")
                return True
            else:
                self.logger.error("Claude Code not responding correctly")
                return False
        except FileNotFoundError:
            self.logger.error(f"Claude Code binary not found at: {self.binary_path}")
            return False
        except Exception as e:
            self.logger.error(f"Error verifying Claude Code: {e}")
            return False
