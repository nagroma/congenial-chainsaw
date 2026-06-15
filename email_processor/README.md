# Email Processor

A unified Python application for processing `.eml` files: parsing, cleaning, extracting attachments, renaming, and converting documents to text.

## Features

- **Email Parsing**: Safely decode quoted-printable, base64, UTF-8 with Apple Mail compatibility
- **Body Cleaning**: Remove attachments, preserve headers, create simplified EML files
- **Attachment Extraction**: Save attachments from emails to a dedicated folder
- **Email Renaming**: Intelligent renaming based on Date/From/Subject headers (PowerShell logic in Python)
- **Duplicate Detection**: SHA256-based duplicate detection during renaming
- **Document Extraction**:
  - PDFs → TXT (with OCR fallback for scanned documents)
  - DOCX → TXT
  - XLSX → CSV (per-sheet)
- **Comprehensive Logging**: Separate logs for each processing step

## Project Structure

```
email_processor/
├── __init__.py                  # Package initialization
├── __main__.py                  # CLI entry point
├── main.py                      # Argument parser & main()
├── pipeline.py                  # Orchestration of all steps
├── config.py                    # Configuration & constants
├── logger.py                    # Logging utilities
├── parser.py                    # Email parsing (extract_text, parse_email)
├── body_cleaner.py              # Email body cleaning & EML creation
├── attachment_extractor.py      # Attachment extraction & saving
├── renamer.py                   # PowerShell renaming logic in Python
├── document_extractor.py        # PDF/DOCX/XLSX extraction
└── utils/
    ├── __init__.py
    ├── file_io.py               # File operations
    └── mime_scanner.py          # MIME type detection
```

## Installation

### Requirements

- Python 3.8+
- Standard library: `email`, `re`, `hashlib`, `datetime`, `os`, `subprocess`

### Optional Dependencies

For full document extraction support:

```bash
pip install python-docx pandas
```

For PDF/OCR extraction:

- `pdftotext` (from poppler-utils)
- `ocrmypdf`

**macOS:**
```bash
brew install poppler ocrmypdf
```

**Ubuntu/Debian:**
```bash
sudo apt-get install poppler-utils ocrmypdf
```

**Windows (with Chocolatey):**
```bash
choco install poppler ocrmypdf
```

## Usage

### Basic: Run entire pipeline

```bash
python -m email_processor
```

### Custom input/output directories

```bash
python -m email_processor --input samples --output output
```

### Skip specific steps

```bash
# Skip email renaming
python -m email_processor --skip-rename

# Skip document extraction
python -m email_processor --skip-documents
```

### All options

```bash
python -m email_processor --help
```

## Workflow

### Step 1: Parse & Clean

1. Reads `.eml` files from `input_dir` (default: `samples/`)
2. Parses using standard email library
3. Extracts attachments → `output/attachments/`
4. Saves cleaned EML files (no attachments) → `output/`
5. Logs to `output/processing.log`

### Step 2: Rename Emails

1. Reads `.eml` files from `input_dir`
2. Extracts Date, From, Subject headers
3. Parses sender name from various formats
4. Sanitizes filename components (alphanumeric + `-_`, max 80 chars)
5. Converts date to YYYY-MM-DD
6. Detects duplicates via SHA256 hash
7. Renames to: `EMAIL_YYYY-MM-DD_FromName_Subject.eml`
8. Handles collisions with `_1`, `_2` suffix
9. Saves to `output/renamed_emails/`
10. Logs to `output/renamer.log`

### Step 3: Extract Documents

1. Processes attachments from `output/attachments/`
2. **PDFs**: Extract text via `pdftotext`; fallback to OCRmyPDF for scanned PDFs
3. **DOCX**: Extract text via `python-docx`
4. **XLSX**: Convert sheets to CSV via `pandas`
5. Saves to `output/attachments_text/`
6. Logs to separate PDF/Doc logs

## Output Structure

```
output/
├── processing.log                   # Email parsing & cleaning log
├── renamer.log                      # Email renaming log
├── EMAIL_*_clean.eml               # Cleaned email files (no attachments)
├── attachments/
│   ├── file1.pdf
│   ├── file2.docx
│   └── ...
├── attachments_text/
│   ├── pdf_extraction.log
│   ├── doc_extraction.log
│   ├── file1.txt
│   ├── file2.txt
│   └── file2__Sheet1.csv
└── renamed_emails/
    ├── EMAIL_2024-01-15_John_ProjectProposal.eml
    ├── EMAIL_2024-01-16_Jane_Meeting_Notes.eml
    └── ...
```

## Configuration

Edit `email_processor/config.py` to customize:

- Input/output directories
- Log file paths
- Filename sanitization rules
- Charset defaults
- OCR thresholds

## Module Descriptions

### `parser.py`

- `extract_text(part)`: Safely decode email part
  - Handles quoted-printable soft line breaks
  - Removes Apple Mail zero-width chars (U+FEFF)
  - Fallback charset handling

- `parse_email(raw_bytes)`: Parse raw EML
  - Returns dict with `plain`, `html`, `attachments`

### `body_cleaner.py`

- `clean_email_body(parsed_email)`: Build cleaned body
- `create_cleaned_eml(raw_bytes, cleaned_body, filename)`: Create simplified EML
- `save_cleaned_email(...)`: Clean, create, and save

### `attachment_extractor.py`

- `extract_attachments(parsed_email, source_filename)`: Extract and save attachments
- Logs each saved attachment
- Skips already-existing files

### `renamer.py` (PowerShell logic in Python)

- `Renamer` class with methods:
  - `sanitize_filename(text)`: Clean filename part
  - `extract_header(raw_content, header_name)`: Regex-based header extraction
  - `extract_sender_name(from_text)`: Parse sender name from various formats
  - `parse_date(date_text)`: Convert to YYYY-MM-DD
  - `detect_duplicate(file_path)`: SHA256-based duplicate detection
  - `resolve_collision(base_name, output_dir)`: Handle filename conflicts
  - `rename_email(eml_path, output_dir)`: Rename single file
  - `rename_all(input_dir, output_dir)`: Rename all EMLs

### `document_extractor.py`

- `DocumentExtractor` class:
  - `is_scanned_pdf(pdf_path)`: Heuristic check for image-based PDFs
  - `extract_pdf(pdf_path, txt_path)`: PDF → TXT (with OCR fallback)
  - `extract_docx(docx_path, txt_path)`: DOCX → TXT
  - `extract_xlsx(xlsx_path)`: XLSX → CSV (per-sheet)
  - `process_all_attachments()`: Process all files in attachment dir

### `pipeline.py`

- `EmailProcessingPipeline` class orchestrates:
  - `step_parse_and_clean()`: Parse, extract, clean
  - `step_rename_emails()`: Rename based on metadata
  - `step_extract_documents()`: Extract text from documents
  - `run()`: Execute full pipeline

### `logger.py`

- `Logger` class:
  - `write(message)`: Log to file and console
  - `section(title)`: Log section header
  - `info()`, `warn()`, `error()`, `success()`, `failure()`: Leveled logging

## Logging

All operations are logged to separate files for auditability:

- `output/processing.log`: Email parsing and cleaning
- `output/renamer.log`: Email renaming details
- `output/attachments_text/pdf_extraction.log`: PDF processing
- `output/attachments_text/doc_extraction.log`: DOCX/XLSX processing

Each log includes:
- Timestamp (via file timestamps)
- Operation type (INFO, WARN, ERROR, ✓, ✗)
- Detailed messages

## Example: Running the Pipeline

```python
from email_processor.pipeline import EmailProcessingPipeline

# Create pipeline
pipe = EmailProcessingPipeline(
    input_dir="samples",
    output_dir="output"
)

# Run all steps
pipe.run()

# Or run specific steps
pipe.step_parse_and_clean()
pipe.step_rename_emails()
pipe.step_extract_documents()
```

## Notes

### Email Renaming Format

Files are renamed to:
```
EMAIL_YYYY-MM-DD_SenderName_Subject.eml
```

Example:
```
EMAIL_2024-01-15_john_doe_Project_Proposal.eml
EMAIL_2024-01-16_jane_smith_Meeting_Notes_1.eml  # Collision handled with _1
```

### Duplicate Detection

Duplicates are detected by comparing SHA256 hashes of the raw `.eml` file contents. If a duplicate is found, the file is not renamed and is logged as a duplicate.

### Scanned PDF Detection

The extractor uses a heuristic: if `pdftotext` produces < 20 bytes of output, the PDF is assumed to be scanned and OCRmyPDF is invoked.

### Charset Handling

- Default charset: UTF-8
- Fallback on decode error: UTF-8 with `errors="replace"`
- Soft line breaks (quoted-printable `=\r\n`, `=\n`) are removed
- Apple Mail zero-width BOM characters (U+FEFF) are removed

## Testing

Run against sample EML files:

```bash
mkdir -p samples
# Add .eml files to samples/
python -m email_processor --input samples --output output
cat output/processing.log
```

## License

See LICENSE file.

## Contributing

See CONTRIBUTING.md for guidelines.
