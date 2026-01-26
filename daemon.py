#!/usr/bin/env python3
"""
Claude Mobile Daemon
Main orchestrator that monitors email and processes tasks
"""

import logging
import os
import signal
import sys
import threading
import time
from pathlib import Path

import yaml
from dotenv import load_dotenv

from claude_runner import ClaudeRunner
from email_monitor import EmailMonitor
from task_queue import TaskQueue


class ClaudeMobileDaemon:
    """Main daemon for Claude Mobile"""

    def __init__(self, config_path: str = None):
        """
        Initialize daemon

        Args:
            config_path: Path to config.yaml
        """
        # Load environment variables
        load_dotenv()

        # Load configuration
        if not config_path:
            config_path = os.environ.get("CLAUDE_CONFIG_PATH", "config.yaml")

        self.config_path = config_path
        self.config = self._load_config()

        # Setup logging
        self._setup_logging()

        # Initialize components
        self.task_queue = TaskQueue(self.config["database"]["path"])
        self.email_monitor = EmailMonitor(self.config["email"], self.task_queue)
        self.claude_runner = ClaudeRunner(self.config["claude"])

        # Control flags
        self.running = False
        self.email_thread = None
        self.processor_thread = None

    def _load_config(self):
        """Load configuration from YAML file"""
        config_path = Path(self.config_path)

        if not config_path.exists():
            print(f"Error: Configuration file not found: {config_path}")
            print("Please copy config.example.yaml to config.yaml and configure it.")
            sys.exit(1)

        with open(config_path, "r") as f:
            config = yaml.safe_load(f)

        # Override email password from environment if set
        if "CLAUDE_EMAIL_PASSWORD" in os.environ:
            config["email"]["password"] = os.environ["CLAUDE_EMAIL_PASSWORD"]

        return config

    def _setup_logging(self):
        """Setup logging configuration"""
        log_config = self.config.get("logging", {})
        log_level = getattr(logging, log_config.get("level", "INFO"))
        log_path = log_config.get("path", "claude_mobile.log")

        # Create formatters
        formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

        # Setup root logger
        logger = logging.getLogger()
        logger.setLevel(log_level)

        # File handler
        file_handler = logging.FileHandler(log_path)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        self.logger = logging.getLogger(__name__)

    def start(self):
        """Start the daemon"""
        self.logger.info("=" * 60)
        self.logger.info("Starting Claude Mobile Daemon")
        self.logger.info("=" * 60)

        # Verify Claude Code is available
        if not self.claude_runner.verify_claude_available():
            self.logger.error("Claude Code is not available. Please install it first.")
            sys.exit(1)

        # Print configuration summary
        self.logger.info(f"Email: {self.config['email']['username']}")
        self.logger.info(f"Workspace: {self.config['claude']['workspace']}")
        self.logger.info(f"Database: {self.config['database']['path']}")
        self.logger.info(f"Poll interval: {self.config['email']['poll_interval']}s")

        # Check queue status
        queue_size = self.task_queue.get_queue_size()
        if queue_size > 0:
            self.logger.info(f"Found {queue_size} queued task(s) from previous run")

        self.running = True

        # Start email monitoring thread
        self.email_thread = threading.Thread(target=self._email_monitor_thread, daemon=True)
        self.email_thread.start()
        self.logger.info("Email monitor thread started")

        # Start task processor thread
        self.processor_thread = threading.Thread(target=self._task_processor_thread, daemon=True)
        self.processor_thread.start()
        self.logger.info("Task processor thread started")

        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

        self.logger.info("Daemon is running. Press Ctrl+C to stop.")

        # Keep main thread alive
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            pass

        self.stop()

    def stop(self):
        """Stop the daemon"""
        self.logger.info("Stopping Claude Mobile Daemon...")
        self.running = False

        # Disconnect email monitor
        if self.email_monitor:
            self.email_monitor.disconnect()

        # Wait for threads to finish
        if self.email_thread and self.email_thread.is_alive():
            self.logger.info("Waiting for email monitor to stop...")
            self.email_thread.join(timeout=5)

        if self.processor_thread and self.processor_thread.is_alive():
            self.logger.info("Waiting for task processor to stop...")
            self.processor_thread.join(timeout=5)

        self.logger.info("Daemon stopped")

    def _signal_handler(self, signum, frame):
        """Handle termination signals"""
        self.logger.info(f"Received signal {signum}")
        self.running = False

    def _email_monitor_thread(self):
        """Email monitoring thread"""
        poll_interval = self.config["email"]["poll_interval"]
        self.email_monitor.monitor_loop(poll_interval)

    def _task_processor_thread(self):
        """Task processor thread"""
        self.logger.info("Task processor started")

        while self.running:
            try:
                # Check if there's already a running task
                if self.task_queue.has_running_task():
                    time.sleep(5)
                    continue

                # Get next task
                task = self.task_queue.get_next_task()
                if not task:
                    # No tasks, wait and check again
                    time.sleep(5)
                    continue

                # Mark task as running
                self.task_queue.start_task(task["id"])
                self.logger.info(f"Processing task {task['id']}: {task['subject']}")

                # Run task
                success, output = self.claude_runner.run_task(task)

                # Update task status
                if success:
                    self.task_queue.complete_task(task["id"], output)
                    self.logger.info(f"Task {task['id']} completed successfully")
                else:
                    self.task_queue.fail_task(task["id"], output)
                    self.logger.error(f"Task {task['id']} failed")

            except Exception as e:
                self.logger.error(f"Error in task processor: {e}")
                time.sleep(5)

        self.logger.info("Task processor stopped")


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description="Claude Mobile Daemon")
    parser.add_argument(
        "--config", default="config.yaml", help="Path to config.yaml (default: config.yaml)"
    )
    parser.add_argument("--status", action="store_true", help="Show queue status and exit")

    args = parser.parse_args()

    if args.status:
        # Show queue status
        load_dotenv()
        config_path = args.config
        if not os.path.exists(config_path):
            print(f"Error: Config file not found: {config_path}")
            sys.exit(1)

        with open(config_path, "r") as f:
            config = yaml.safe_load(f)

        queue = TaskQueue(config["database"]["path"])
        queued = queue.get_queue_size()
        running = queue.has_running_task()

        print("Claude Mobile - Queue Status")
        print("=" * 40)
        print(f"Queued tasks: {queued}")
        print(f"Running task: {'Yes' if running else 'No'}")

        # Show recent tasks
        recent = queue.get_all_tasks(limit=5)
        if recent:
            print("\nRecent tasks:")
            for task in recent:
                status_icon = {"queued": "⏳", "running": "▶️", "completed": "✓", "failed": "✗"}.get(
                    task["status"], "?"
                )
                print(f"  {status_icon} [{task['id']}] {task['subject']} ({task['status']})")

        sys.exit(0)

    # Start daemon
    daemon = ClaudeMobileDaemon(config_path=args.config)
    daemon.start()


if __name__ == "__main__":
    main()
