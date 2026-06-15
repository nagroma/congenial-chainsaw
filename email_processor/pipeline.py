"""Pipeline: orchestrate all processing steps."""

import os
import shutil
from . import (
    config, logger, parser, attachment_extractor, body_cleaner,
    renamer, document_extractor
)
from .utils import file_io


class EmailProcessingPipeline:
    """Main pipeline: parse, clean, extract, rename, and process documents."""

    def __init__(self, input_dir=config.INPUT_DIR, output_dir=config.OUTPUT_DIR):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.log = logger.Logger(config.EMAIL_PROCESSING_LOG)

    def clean_output(self):
        """Delete and recreate the output subdirectories, removing all prior results."""
        dirs_to_clean = [
            config.ATTACHMENTS_DIR,
            config.ATTACHMENTS_TEXT_DIR,
            config.RENAMED_DIR,
        ]
        for d in dirs_to_clean:
            if os.path.exists(d):
                shutil.rmtree(d)
                self.log.info(f"Cleaned: {d}")

    def reset_logs(self):
        """Clear all log files."""
        self.log.clear()
        logger.Logger(config.PDF_EXTRACTION_LOG).clear()
        logger.Logger(config.DOC_EXTRACTION_LOG).clear()
        logger.Logger(config.RENAMER_LOG).clear()

    def ensure_directories(self):
        """Create all necessary directories."""
        file_io.ensure_dir(self.output_dir)
        file_io.ensure_dir(config.ATTACHMENTS_DIR)
        file_io.ensure_dir(config.ATTACHMENTS_TEXT_DIR)
        file_io.ensure_dir(config.RENAMED_DIR)

    def step_parse_and_clean(self):
        """Parse emails, extract attachments, and clean bodies."""
        self.log.section("EMAIL PARSING & CLEANING STARTED")

        if not os.path.exists(self.input_dir):
            self.log.error(f"Input directory not found: {self.input_dir}")
            return 0

        eml_files = file_io.list_files(self.input_dir, extension=".eml")

        if not eml_files:
            self.log.warn(f"No .eml files found in {self.input_dir}")
            return 0

        processed_count = 0

        for filename in eml_files:
            eml_path = os.path.join(self.input_dir, filename)

            self.log.info(f"Processing: {filename}")

            # Read raw email
            raw = file_io.read_binary(eml_path)

            # Parse
            parsed = parser.parse_email(raw)

            # Extract attachments
            extracted = attachment_extractor.extract_attachments(parsed, filename)

            if extracted:
                for attach_name, attach_path in extracted:
                    self.log.info(f"  → Attachment: {attach_name}")

            # Clean and save email
            cleaned_path = body_cleaner.save_cleaned_email(
                raw, parsed, filename, self.output_dir
            )

            self.log.success(f"Saved cleaned email: {os.path.basename(cleaned_path)}")
            processed_count += 1

        self.log.section(f"EMAIL PARSING & CLEANING COMPLETE ({processed_count} files)")
        return processed_count

    def step_rename_emails(self):
        """Rename emails based on metadata."""
        r = renamer.Renamer()
        r.rename_all(self.input_dir, config.RENAMED_DIR)

    def step_extract_documents(self):
        """Extract text from PDF, DOCX, XLSX attachments."""
        extractor = document_extractor.DocumentExtractor()
        extractor.process_all_attachments()

    def run(self, skip_rename=False, skip_documents=False, clean_output=False):
        """Run the complete pipeline."""
        self.log.section("EMAIL PROCESSING PIPELINE STARTED")

        self.reset_logs()
        self.ensure_directories()

        if clean_output:
            self.log.section("CLEANING OUTPUT DIRECTORIES")
            self.clean_output()

        self.step_parse_and_clean()

        if not skip_rename:
            self.step_rename_emails()

        if not skip_documents:
            self.step_extract_documents()

        self.log.section("EMAIL PROCESSING PIPELINE COMPLETE")
        self.log.info(f"Output directory: {os.path.abspath(self.output_dir)}")
