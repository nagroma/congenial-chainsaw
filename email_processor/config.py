"""Configuration and constants."""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
INPUT_DIR = "incomming_emails"
OUTPUT_DIR = "processed_output"
ATTACHMENTS_DIR = os.path.join(OUTPUT_DIR, "attachments")
ATTACHMENTS_TEXT_DIR = os.path.join(OUTPUT_DIR, "attachments_text")
RENAMED_DIR = os.path.join(OUTPUT_DIR, "renamed_emails")

LOG_DIR = OUTPUT_DIR
EMAIL_PROCESSING_LOG = os.path.join(LOG_DIR, "processing.log")
PDF_EXTRACTION_LOG = os.path.join(ATTACHMENTS_TEXT_DIR, "pdf_extraction.log")
DOC_EXTRACTION_LOG = os.path.join(ATTACHMENTS_TEXT_DIR, "doc_extraction.log")
RENAMER_LOG = os.path.join(LOG_DIR, "renamer.log")

FILENAME_SANITIZE_MAX_LENGTH = 80
FILENAME_VALID_CHARS_PATTERN = r'[^a-zA-Z0-9_\-]'
DEFAULT_CHARSET = "utf-8"
SCANNED_PDF_SIZE_THRESHOLD = 20
