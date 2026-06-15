"""MIME type detection."""

import os


def get_mime_type(filename):
    """Determine MIME type from filename."""
    _, ext = os.path.splitext(filename)
    ext = ext.lower()

    mime_map = {
        ".pdf": "application/pdf",
        ".txt": "text/plain",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ".doc": "application/msword",
        ".xls": "application/vnd.ms-excel",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".zip": "application/zip",
    }

    return mime_map.get(ext, "application/octet-stream")


def is_pdf(filename):
    return filename.lower().endswith(".pdf")


def is_docx(filename):
    return filename.lower().endswith(".docx")


def is_xlsx(filename):
    return filename.lower().endswith(".xlsx")


def is_image(filename):
    exts = [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff"]
    return any(filename.lower().endswith(ext) for ext in exts)
