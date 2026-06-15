"""Centralized logging utilities."""

import os
from datetime import datetime


class Logger:
    def __init__(self, log_file, print_to_console=True):
        self.log_file = log_file
        self.print_to_console = print_to_console
        os.makedirs(os.path.dirname(log_file), exist_ok=True)

    def write(self, message):
        """Write message to log file and optionally to console."""
        if self.print_to_console:
            print(message)
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(message + "\n")

    def clear(self):
        """Clear log file."""
        with open(self.log_file, "w", encoding="utf-8") as f:
            f.write("")

    def section(self, title):
        """Write a section header."""
        msg = f"\n{'='*50}\n{title}\n{'='*50}\n"
        self.write(msg)

    def info(self, message):
        """Log info-level message."""
        self.write(f"[INFO] {message}")

    def warn(self, message):
        """Log warning-level message."""
        self.write(f"[WARN] {message}")

    def error(self, message):
        """Log error-level message."""
        self.write(f"[ERROR] {message}")

    def success(self, message):
        """Log success message."""
        self.write(f"[✓] {message}")

    def failure(self, message):
        """Log failure message."""
        self.write(f"[✗] {message}")
