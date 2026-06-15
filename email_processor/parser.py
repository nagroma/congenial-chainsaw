"""Email parsing: extract and decode text, attachments, and metadata."""

from email import policy
from email.parser import BytesParser

from . import config


def extract_text(part):
    """
    Safely extract and decode text from an email part.
    Handles:
    - quoted-printable
    - base64
    - UTF-8
    - malformed Apple Mail encodings
    - soft line breaks
    """

    raw = part.get_payload(decode=True)

    if raw is None:
        payload = part.get_payload()
        if isinstance(payload, str):
            return payload
        return ""

    charset = part.get_content_charset() or config.DEFAULT_CHARSET

    try:
        text = raw.decode(charset, errors="replace")
    except:
        text = raw.decode(config.DEFAULT_CHARSET, errors="replace")

    text = text.replace("=\r\n", "").replace("=\n", "")
    text = text.replace("\ufeff", "")

    return text


def parse_email(raw_bytes):
    """
    Parse an email and extract:
    - plain text body
    - html body
    - list of attachments (filename + bytes)
    """

    msg = BytesParser(policy=policy.default).parsebytes(raw_bytes)

    result = {
        "plain": None,
        "html": None,
        "attachments": []
    }

    for part in msg.walk():
        ctype = part.get_content_type()

        if part.is_multipart():
            continue

        if ctype == "text/plain" and result["plain"] is None:
            result["plain"] = extract_text(part)

        elif ctype == "text/html" and result["html"] is None:
            result["html"] = extract_text(part)

        elif part.get_filename():
            result["attachments"].append({
                "filename": part.get_filename(),
                "data": part.get_payload(decode=True)
            })

    if result["plain"] is None:
        result["plain"] = ""

    return result
