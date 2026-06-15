"""File I/O utilities."""

import os


def ensure_dir(path):
    """Ensure directory exists."""
    os.makedirs(path, exist_ok=True)


def file_exists(path):
    """Check if file exists."""
    return os.path.exists(path)


def read_binary(path):
    """Read file as binary."""
    with open(path, "rb") as f:
        return f.read()


def write_binary(path, data):
    """Write binary data to file."""
    ensure_dir(os.path.dirname(path))
    with open(path, "wb") as f:
        f.write(data)


def write_text(path, text, encoding="utf-8"):
    """Write text to file."""
    ensure_dir(os.path.dirname(path))
    with open(path, "w", encoding=encoding) as f:
        f.write(text)


def read_text(path, encoding="utf-8", errors="strict"):
    """Read text from file."""
    with open(path, "r", encoding=encoding, errors=errors) as f:
        return f.read()


def get_file_size(path):
    """Get file size in bytes."""
    return os.path.getsize(path)


def list_files(directory, extension=None):
    """List files in directory, optionally filtered by extension."""
    if not os.path.exists(directory):
        return []
    files = os.listdir(directory)
    if extension:
        extension = extension if extension.startswith(".") else f".{extension}"
        files = [f for f in files if f.lower().endswith(extension)]
    return files
