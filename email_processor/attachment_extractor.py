"""Extract and save attachments from emails."""

import os
from . import logger, config
from .utils import file_io


def extract_attachments(parsed_email, source_filename):
    """
    Extract attachments from parsed email.
    Returns list of (filename, save_path) tuples.
    """
    log = logger.Logger(config.EMAIL_PROCESSING_LOG)
    attachments = parsed_email.get("attachments", [])

    if not attachments:
        return []

    extracted = []
    file_io.ensure_dir(config.ATTACHMENTS_DIR)

    for attachment in attachments:
        filename = attachment.get("filename", "unknown")
        data = attachment.get("data", b"")

        save_path = os.path.join(config.ATTACHMENTS_DIR, filename)

        if not file_io.file_exists(save_path):
            file_io.write_binary(save_path, data)
            log.success(f"Saved attachment: {filename}")
        else:
            log.info(f"Attachment already exists (skipped): {filename}")

        extracted.append((filename, save_path))

    return extracted
