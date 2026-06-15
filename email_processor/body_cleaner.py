"""Clean email bodies and create simplified EML files."""

from email import policy
from email.parser import BytesParser
from email.message import EmailMessage
import os

from . import config, logger
from .utils import file_io


def clean_email_body(parsed_email):
    """
    Build a cleaned email body.
    - Starts with plain text
    - Appends list of removed attachments
    """
    plain = parsed_email.get("plain", "") or ""
    attachments = parsed_email.get("attachments", [])

    cleaned_body = plain.strip() + "\n\n"

    if attachments:
        cleaned_body += "=== ATTACHMENTS REMOVED ===\n"
        for attachment in attachments:
            filename = attachment.get("filename", "unknown")
            cleaned_body += f"- {filename}\n"

    return cleaned_body


def create_cleaned_eml(raw_bytes, cleaned_body, source_filename):
    """
    Create a simplified EML with:
    - Original headers (except MIME/content-related)
    - Cleaned body
    """
    msg = BytesParser(policy=policy.default).parsebytes(raw_bytes)
    new_msg = EmailMessage()

    # Copy headers, skip MIME-related ones
    skip_headers = {
        "content-type",
        "content-transfer-encoding",
        "mime-version",
        "content-disposition",
        "content-id",
        "content-language",
        "content-location",
    }

    for header, value in msg.items():
        if header.lower() not in skip_headers:
            new_msg[header] = value

    # Set payload with UTF-8 encoding
    new_msg.set_payload(cleaned_body.encode("utf-8"))
    new_msg["Content-Type"] = "text/plain; charset=utf-8"
    new_msg["Content-Transfer-Encoding"] = "8bit"

    return new_msg.as_bytes()


def save_cleaned_email(raw_bytes, parsed_email, source_filename, output_dir):
    """
    Clean and save email.
    Returns output path.
    """
    log = logger.Logger(config.EMAIL_PROCESSING_LOG)

    cleaned_body = clean_email_body(parsed_email)
    cleaned_bytes = create_cleaned_eml(raw_bytes, cleaned_body, source_filename)

    out_name = source_filename.replace(".eml", "_clean.eml")
    out_path = os.path.join(output_dir, out_name)

    file_io.ensure_dir(output_dir)
    file_io.write_binary(out_path, cleaned_bytes)

    return out_path
