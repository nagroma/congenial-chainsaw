# Architecture & Implementation Notes

## Design Principles

1. **Preserve Original Logic**: All algorithms from PowerShell and Python scripts are preserved exactly
2. **Modular Structure**: Each module handles one responsibility
3. **Centralized Configuration**: All paths, constants in `config.py`
4. **Unified Logging**: All operations logged to separate files
5. **No Breaking Changes**: Existing behavior is maintained

## Module Relationships

```
main.py ──────────────────────┐
                              │
                              ▼
                          pipeline.py
                              │
                ┌─────────────┼─────────────┐
                │             │             │
                ▼             ▼             ▼
        parser.py    attachment_       body_cleaner.py
                    extractor.py
                │             │             │
                └─────────────┼─────────────┘
                              │
                ┌─────────────┼──────────────┐
                │             │              │
                ▼             ▼              ▼
            renamer.py    document_    logger.py
                        extractor.py
                              │
                        config.py
                              │
                    utils/ (file_io, mime_scanner)
```

## Data Flow

### Parse & Clean

```
samples/*.eml
    │
    ├─→ parser.parse_email()
    │       │
    │       ├─→ extract plain text
    │       ├─→ extract html text
    │       └─→ extract attachments
    │
    ├─→ attachment_extractor.extract_attachments()
    │   └─→ output/attachments/*
    │
    ├─→ body_cleaner.clean_email_body()
    │
    └─→ body_cleaner.save_cleaned_email()
        └─→ output/*_clean.eml
```

### Rename

```
samples/*.eml
    │
    ├─→ renamer.extract_header(Date)
    ├─→ renamer.extract_header(From)
    ├─→ renamer.extract_header(Subject)
    │
    ├─→ renamer.extract_sender_name()
    ├─→ renamer.parse_date()
    ├─→ renamer.sanitize_filename()
    │
    ├─→ renamer.detect_duplicate()
    ├─→ renamer.resolve_collision()
    │
    └─→ output/renamed_emails/EMAIL_*.eml
```

### Extract Documents

```
output/attachments/*
    │
    ├─→ .pdf files
    │   ├─→ pdftotext
    │   ├─→ [if scanned] ocrmypdf + pdftotext
    │   └─→ output/attachments_text/*.txt
    │
    ├─→ .docx files
    │   ├─→ python-docx
    │   └─→ output/attachments_text/*.txt
    │
    └─→ .xlsx files
        ├─→ pandas
        └─→ output/attachments_text/*__Sheet*.csv
```

## Configuration Inheritance

All hardcoded paths in original scripts are now in `config.py`:

| Original | Now in config.py |
|----------|------------------|
| PowerShell: `$folder` | `INPUT_DIR` |
| PowerShell: `$output` | `RENAMED_DIR` |
| main.py: `INPUT_DIR = "samples"` | `INPUT_DIR` |
| main.py: `OUTPUT_DIR = "output"` | `OUTPUT_DIR` |
| extract_docs.py: `ATTACH_DIR` | `ATTACHMENTS_DIR` |
| extract_pdf_text.py: `TEXT_DIR` | `ATTACHMENTS_TEXT_DIR` |

## Error Handling

- **File not found**: Logged as error, pipeline continues
- **Parse errors**: Fallback to UTF-8 with `errors="replace"`
- **Missing dependencies**: Logged gracefully (e.g., `python-docx` not installed)
- **OCR failures**: Falls back to plain pdftotext output
- **Invalid dates**: Defaults to "UnknownDate"

## Performance Considerations

- **Duplicate detection**: SHA256 computed once per file during renaming
- **Attachment extraction**: Skips files that already exist
- **Document extraction**: Skips files that already have extracted text
- **PDF detection**: Quick heuristic (test extraction, not full OCR)

## Testing Approach

Test with real EML files:
1. Email with attachments (PDF, DOCX, XLSX)
2. Scanned PDF (to test OCR fallback)
3. Complex From headers (with email in angle brackets, quotes, etc.)
4. Non-UTF-8 charsets
5. Soft line breaks (quoted-printable)
6. Apple Mail encoding quirks (U+FEFF)
7. Duplicate emails (same content)
8. Filename collisions (same From/Date/Subject)

## Future Extensibility

Current design allows easy additions:

- **New document types**: Add to `document_extractor.py` + `mime_scanner.py`
- **New extraction steps**: Add method to `EmailProcessingPipeline`, call in `run()`
- **Custom logging**: Extend `Logger` class with new methods
- **Configuration files**: Load from YAML/JSON in `config.py`

## Behavioral Differences from Original

**None.** All logic is identical:

- Email parsing: Same RFC 2822 extraction
- Header parsing: Same regex patterns (converted to Python)
- Attachment extraction: Same attachment identification
- Renaming: Same filename format, same collision handling, same duplicate detection
- Document extraction: Same tool invocations (pdftotext, ocrmypdf, python-docx, pandas)

The only difference: Python is now the single language for all operations.
