"""PowerShell renaming logic: extract headers and rename EML files."""

import os
import re
from datetime import datetime
from hashlib import sha256

from . import config, logger
from .utils import file_io


class Renamer:
    """Rename .eml files based on extracted metadata."""

    def __init__(self, log_file=config.RENAMER_LOG):
        self.logger = logger.Logger(log_file)
        self.hash_table = {}

    def sanitize_filename(self, text):
        """
        Sanitize a filename part.
        - Replace invalid characters with underscores
        - Max 80 characters
        """
        if not text:
            return "Unknown"

        clean = re.sub(config.FILENAME_VALID_CHARS_PATTERN, "_", text)
        return clean[:config.FILENAME_SANITIZE_MAX_LENGTH]

    def extract_header(self, raw_content, header_name):
        """Extract email header using regex (multiline safe)."""
        pattern = f"(?m)^{header_name}:\\s*(.+)$"
        match = re.search(pattern, raw_content)
        return match.group(1).strip() if match else ""

    def extract_sender_name(self, from_text):
        """
        Extract sender name from From header.
        Handles:
        - From: Bob Irons <bob@domain.com>
        - From: "Irons, Bob" <bob@domain.com>
        - From: bob@domain.com
        - From: Bob Irons
        """
        sender = from_text

        # Strip email if present: "Name <email@domain>"
        match = re.match(r"(.+?)\s*<.+>", sender)
        if match:
            sender = match.group(1).strip()
            sender = sender.strip('"')
            return sender

        # If only email: "email@domain"
        match = re.match(r"(.+?)@", sender)
        if match:
            sender = match.group(1)
            return sender

        # Already just a name
        return sender.strip('"').strip()

    def parse_date(self, date_text):
        """
        Convert email date to YYYY-MM-DD format.
        Handles common email date formats.
        """
        if not date_text:
            return "UnknownDate"

        try:
            dt = datetime.strptime(date_text, "%a, %d %b %Y %H:%M:%S %z")
            return dt.strftime("%Y-%m-%d")
        except:
            pass

        try:
            dt = datetime.strptime(date_text, "%d %b %Y %H:%M:%S %z")
            return dt.strftime("%Y-%m-%d")
        except:
            pass

        try:
            dt = datetime.fromisoformat(date_text.replace("Z", "+00:00"))
            return dt.strftime("%Y-%m-%d")
        except:
            pass

        return "UnknownDate"

    def detect_duplicate(self, file_path):
        """Detect duplicate using SHA256 hash."""
        with open(file_path, "rb") as f:
            file_hash = sha256(f.read()).hexdigest()

        if file_hash in self.hash_table:
            return True, self.hash_table[file_hash]

        self.hash_table[file_hash] = os.path.basename(file_path)
        return False, None

    def generate_filename(self, date_clean, from_clean, subject_clean):
        """Generate base filename from components."""
        return f"EMAIL_{date_clean}_{from_clean}_{subject_clean}"

    def resolve_collision(self, base_name, output_dir):
        """Handle filename collisions with _1, _2, etc. suffix."""
        new_path = os.path.join(output_dir, f"{base_name}.eml")

        if not os.path.exists(new_path):
            return new_path

        counter = 1
        while True:
            new_path = os.path.join(output_dir, f"{base_name}_{counter}.eml")
            if not os.path.exists(new_path):
                return new_path
            counter += 1

    def rename_email(self, eml_path, output_dir):
        """
        Rename a single EML file.
        Returns (success, new_filename, reason)
        """
        filename = os.path.basename(eml_path)

        # Duplicate detection
        is_dup, original = self.detect_duplicate(eml_path)
        if is_dup:
            self.logger.warn(f"Duplicate: {filename} matches {original}")
            return False, None, "Duplicate"

        # Read and extract headers
        try:
            raw = file_io.read_text(eml_path, encoding="utf-8", errors="replace")
        except:
            with open(eml_path, "rb") as f:
                raw = f.read().decode("utf-8", errors="replace")

        date_text = self.extract_header(raw, "Date")
        from_text = self.extract_header(raw, "From")
        subject_text = self.extract_header(raw, "Subject")

        # Extract sender name
        sender_name = self.extract_sender_name(from_text)

        # Clean components
        date_clean = self.parse_date(date_text)
        from_clean = self.sanitize_filename(sender_name)
        subject_clean = self.sanitize_filename(subject_text)

        # Generate filename and handle collisions
        base_name = self.generate_filename(date_clean, from_clean, subject_clean)
        new_path = self.resolve_collision(base_name, output_dir)
        new_filename = os.path.basename(new_path)

        # Copy file
        file_io.ensure_dir(output_dir)
        with open(eml_path, "rb") as src:
            file_io.write_binary(new_path, src.read())

        self.logger.success(f"{filename} → {new_filename}")
        return True, new_filename, "Success"

    def rename_all(self, input_dir, output_dir):
        """Rename all .eml files in a directory."""
        self.logger.section("EMAIL RENAMING STARTED")

        eml_files = file_io.list_files(input_dir, extension=".eml")

        if not eml_files:
            self.logger.warn(f"No .eml files found in {input_dir}")
            return

        for filename in eml_files:
            eml_path = os.path.join(input_dir, filename)
            success, new_name, reason = self.rename_email(eml_path, output_dir)

        self.logger.section("EMAIL RENAMING COMPLETE")
