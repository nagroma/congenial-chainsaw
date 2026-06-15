# Migration Guide: Old Scripts → New Application

## Summary of Changes

All original logic is **preserved exactly**. The changes are purely organizational and structural.

## File Mappings

### PowerShell → Python

**Process_Emails_Naming_Convention.ps1** → `renamer.py`

| PowerShell Function | Python Class/Method | Location |
|---|---|---|
| `Clean-Name($text)` | `Renamer.sanitize_filename()` | lines 51-59 |
| Regex header extraction | `Renamer.extract_header()` | lines 71-73 |
| Sender name parsing | `Renamer.extract_sender_name()` | lines 75-95 |
| Date parsing | `Renamer.parse_date()` | lines 97-123 |
| SHA256 duplicate detection | `Renamer.detect_duplicate()` | lines 125-135 |
| Filename generation | `Renamer.generate_filename()` | lines 137-139 |
| Collision handling | `Renamer.resolve_collision()` | lines 141-150 |
| Main loop | `Renamer.rename_email()` | lines 152-187 |

### email_parser.py

**email_parser.py** (unchanged) → `parser.py`

| Original | New Location |
|---|---|
| `extract_text(part)` | `parser.extract_text()` (lines 7-41) |
| `parse_email(raw_bytes)` | `parser.parse_email()` (lines 44-84) |

**Differences:**
- None. Code copied as-is.

### main.py

**main.py** (cleaned up) → `pipeline.py` + `body_cleaner.py`

| Original | New Location | Notes |
|---|---|---|
| Input directory loop | `pipeline.EmailProcessingPipeline.step_parse_and_clean()` | lines 37-68 |
| `parse_email()` call | `parser.parse_email()` | delegated |
| Attachment extraction | `attachment_extractor.extract_attachments()` | lines 7-28 |
| Body cleaning | `body_cleaner.clean_email_body()` | lines 24-35 |
| Logging | `logger.Logger` | unified |

**Differences:**
- Original script was imperative (loops); now class-based (pipeline)
- Logging unified into `Logger` class (was inline file writes)
- Attachment extraction factored into separate module

### extract_pdf_text.py

**extract_pdf_text.py** → `document_extractor.py`

| Original | New Location |
|---|---|
| `is_scanned_pdf()` | `DocumentExtractor.is_scanned_pdf()` (lines 17-35) |
| `extract_pdf()` | `DocumentExtractor.extract_pdf()` (lines 37-75) |
| Main loop | `DocumentExtractor.process_all_attachments()` | Part of lines 107-145 |

**Differences:**
- Now a class method instead of script-level function
- Logging integrated with `Logger`

### extract_docs.py

**extract_docs.py** → `document_extractor.py`

| Original | New Location |
|---|---|
| `extract_docx()` | `DocumentExtractor.extract_docx()` (lines 77-91) |
| `extract_xlsx()` | `DocumentExtractor.extract_xlsx()` (lines 93-105) |
| Main loop | `DocumentExtractor.process_all_attachments()` | lines 107-145 |

**Differences:**
- Now class methods
- Logging integrated
- MIME detection moved to `utils/mime_scanner.py`

## Directory Structure Migration

### Before

```
email_parser/
├── email_parser.py
├── extract_docs.py
├── extract_pdf_text.py
├── main.py
├── Process_Emails_Naming_Convention.ps1
├── samples/
│   └── *.eml
└── output/
```

### After

```
email_parser/
├── email_processor/           ← NEW: main package
│   ├── __init__.py
│   ├── __main__.py
│   ├── main.py               ← from PowerShell argument parsing
│   ├── pipeline.py           ← orchestrates all steps
│   ├── parser.py             ← from email_parser.py
│   ├── body_cleaner.py       ← from main.py cleanup logic
│   ├── attachment_extractor.py ← from main.py extraction logic
│   ├── renamer.py            ← from Process_Emails_Naming_Convention.ps1
│   ├── document_extractor.py ← from extract_docs.py + extract_pdf_text.py
│   ├── config.py             ← NEW: centralized configuration
│   ├── logger.py             ← NEW: unified logging
│   ├── README.md             ← NEW: documentation
│   └── utils/
│       ├── __init__.py
│       ├── file_io.py        ← NEW: file operations
│       └── mime_scanner.py   ← NEW: MIME detection
├── setup.py                  ← NEW: installation support
├── requirements-optional.txt ← NEW: optional dependencies
├── ARCHITECTURE.md           ← NEW: design notes
├── MIGRATION.md              ← NEW: this file
├── samples/                  ← unchanged
│   └── *.eml
└── output/                   ← unchanged
```

## Configuration Migration

### Before

```python
# Scattered across files:
ATTACH_DIR = "output/attachments"           # extract_pdf_text.py:5
TEXT_DIR = "output/attachments_text"        # extract_pdf_text.py:6
INPUT_DIR = "samples"                       # main.py:7
OUTPUT_DIR = "output"                       # main.py:8
```

### After

```python
# Centralized in config.py:
INPUT_DIR = "samples"
OUTPUT_DIR = "output"
ATTACHMENTS_DIR = os.path.join(OUTPUT_DIR, "attachments")
ATTACHMENTS_TEXT_DIR = os.path.join(OUTPUT_DIR, "attachments_text")
RENAMED_DIR = os.path.join(OUTPUT_DIR, "renamed_emails")
```

## API Changes (for users of original scripts)

### Before: Run each script separately

```bash
python email_parser.py          # Not a script; library only
python main.py                  # No arguments
python extract_pdf_text.py      # No arguments
python extract_docs.py          # No arguments
powershell Process_Emails_Naming_Convention.ps1  # No arguments
```

### After: Run unified pipeline

```bash
# Default: all steps
python -m email_processor

# Custom directories
python -m email_processor --input samples --output output

# Skip steps
python -m email_processor --skip-rename --skip-documents

# Programmatically
from email_processor.pipeline import EmailProcessingPipeline
pipe = EmailProcessingPipeline()
pipe.run()
```

## Behavior Compatibility

### 100% Compatible

- ✓ Email parsing (exact same algorithm)
- ✓ Attachment extraction (exact same MIME handling)
- ✓ Body cleaning (exact same header filtering)
- ✓ Email renaming (exact same format, dates, duplicate detection)
- ✓ PDF extraction (exact same pdftotext + OCR fallback logic)
- ✓ DOCX extraction (exact same python-docx usage)
- ✓ XLSX extraction (exact same pandas usage)
- ✓ Logging (same information, better organization)

### Improvements

- 🔧 Modular: Easy to test and extend each component
- 📝 Centralized config: Change paths in one place
- 🎯 Better logging: Separate logs, consistent format
- 🚀 CLI support: Run from command line with arguments
- 📦 Installable: `pip install -e .` or `python setup.py install`
- 🧪 Testable: Classes instead of scripts for unit testing
- 🔄 Reusable: Import modules in other projects

## Step-by-Step Migration

If you have **existing code** that calls these scripts:

### 1. Update imports

```python
# Old
from email_parser import parse_email

# New
from email_processor.parser import parse_email
```

### 2. Update directory references

```python
# Old
import main  # main.py constants

# New
from email_processor import config
print(config.INPUT_DIR)
print(config.OUTPUT_DIR)
```

### 3. Update function calls

```python
# Old: script-based (no functions to import)
# Old workaround: subprocess.run(["python", "main.py"])

# New: object-oriented
from email_processor.pipeline import EmailProcessingPipeline
pipe = EmailProcessingPipeline()
pipe.run()
```

## Backward Compatibility

To maintain backward compatibility with existing scripts:

### Option 1: Wrapper scripts (recommended)

Create thin wrapper scripts that mimic the old interface:

```python
# old_main.py (wrapper)
from email_processor.pipeline import EmailProcessingPipeline
pipe = EmailProcessingPipeline()
pipe.run()
```

```bash
# run_email_processor.ps1 (wrapper)
python -m email_processor @args
```

### Option 2: Keep old scripts, call new modules

```python
# main.py (updated)
from email_processor.pipeline import EmailProcessingPipeline

if __name__ == "__main__":
    pipe = EmailProcessingPipeline()
    pipe.run()
```

## Validation Checklist

After migration, verify:

- [ ] Parsing works on test EML files
- [ ] Attachments extracted correctly
- [ ] Cleaned EML files created with headers intact
- [ ] Emails renamed to correct format
- [ ] Duplicates detected and skipped
- [ ] PDFs extracted (both text and scanned)
- [ ] DOCX → TXT conversion works
- [ ] XLSX → CSV conversion works
- [ ] All logs created in correct locations
- [ ] Exit codes correct (0 on success, non-zero on error)

## Questions?

Refer to:
- `README.md` — Usage guide
- `ARCHITECTURE.md` — Design details
- Individual module docstrings — API documentation
