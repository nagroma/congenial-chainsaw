"""Document extraction: PDFs, Word docs, Excel sheets."""

import os
import subprocess
import sys
from . import config, logger
from .utils import file_io, mime_scanner


class DocumentExtractor:
    """Extract text from attachments."""

    def __init__(self):
        self.logger_pdf = logger.Logger(config.PDF_EXTRACTION_LOG)
        self.logger_docs = logger.Logger(config.DOC_EXTRACTION_LOG)

    def is_scanned_pdf(self, pdf_path):
        """
        Quick heuristic: if pdftotext produces empty output,
        the PDF is likely scanned (image-based).
        """
        test_output = pdf_path + ".test.txt"
        try:
            subprocess.run(
                ["pdftotext", "-layout", pdf_path, test_output],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            size = file_io.get_file_size(test_output)
            os.remove(test_output)
            return size < config.SCANNED_PDF_SIZE_THRESHOLD
        except:
            return True

    def extract_pdf(self, pdf_path, txt_path):
        """
        Extract text from a PDF using pdftotext.
        If the PDF is scanned, run OCRmyPDF first.
        """
        filename = os.path.basename(pdf_path)
        self.logger_pdf.info(f"Processing: {filename}")

        try:
            subprocess.run(
                ["pdftotext", "-layout", pdf_path, txt_path],
                check=True
            )
            if file_io.get_file_size(txt_path) > config.SCANNED_PDF_SIZE_THRESHOLD:
                self.logger_pdf.success(f"Extracted with pdftotext: {filename}")
                return
            else:
                self.logger_pdf.warn(f"pdftotext empty output (likely scanned): {filename}")
                if os.path.exists(txt_path):
                    os.remove(txt_path)
        except Exception as e:
            self.logger_pdf.warn(f"pdftotext failed: {e}")
            if os.path.exists(txt_path):
                os.remove(txt_path)

        # OCR fallback
        self.logger_pdf.info(f"Running OCRmyPDF on {filename}")
        base, _ = os.path.splitext(pdf_path)
        temp_pdf = base + "_ocr.pdf"

        try:
            subprocess.run(
                [sys.executable, "-m", "ocrmypdf", "--deskew", "--rotate-pages", pdf_path, temp_pdf],
                check=True
            )
            subprocess.run(
                ["pdftotext", "-layout", temp_pdf, txt_path],
                check=True
            )
            self.logger_pdf.success(f"Extracted with OCR + pdftotext: {filename}")
        except Exception as e:
            self.logger_pdf.failure(f"OCR extraction failed: {e}")
            if os.path.exists(txt_path):
                os.remove(txt_path)
        finally:
            if os.path.exists(temp_pdf):
                os.remove(temp_pdf)

    def extract_docx(self, docx_path, txt_path):
        """Extract text from DOCX file."""
        try:
            from docx import Document
        except ImportError:
            self.logger_docs.error("python-docx not installed")
            return

        filename = os.path.basename(docx_path)
        self.logger_docs.info(f"Processing Word file: {filename}")

        try:
            doc = Document(docx_path)
            text = "\n".join([para.text for para in doc.paragraphs])

            file_io.write_text(txt_path, text)
            self.logger_docs.success(f"Extracted DOCX → TXT: {filename}")
        except Exception as e:
            self.logger_docs.failure(f"Failed to extract DOCX: {e}")

    def extract_xlsx(self, xlsx_path):
        """Extract Excel sheets to CSV files."""
        try:
            import pandas as pd
        except ImportError:
            self.logger_docs.error("pandas not installed")
            return

        filename = os.path.basename(xlsx_path)
        base = filename.replace(".xlsx", "")

        self.logger_docs.info(f"Processing Excel file: {filename}")

        try:
            sheets = pd.ExcelFile(xlsx_path).sheet_names
            for sheet in sheets:
                df = pd.read_excel(xlsx_path, sheet_name=sheet)
                csv_path = os.path.join(
                    config.ATTACHMENTS_TEXT_DIR,
                    f"{base}__{sheet}.csv"
                )
                df.to_csv(csv_path, index=False)
                self.logger_docs.success(f"Extracted sheet '{sheet}' → CSV")
        except Exception as e:
            self.logger_docs.failure(f"Failed to extract XLSX: {e}")

    def process_all_attachments(self):
        """Process all attachments in the attachment directory."""
        if not os.path.exists(config.ATTACHMENTS_DIR):
            return

        self.logger_pdf.section("PDF EXTRACTION STARTED")
        self.logger_docs.section("DOCUMENT EXTRACTION STARTED")

        file_io.ensure_dir(config.ATTACHMENTS_TEXT_DIR)

        for filename in file_io.list_files(config.ATTACHMENTS_DIR):
            full_path = os.path.join(config.ATTACHMENTS_DIR, filename)

            # PDFs
            if mime_scanner.is_pdf(filename):
                txt_path = os.path.join(
                    config.ATTACHMENTS_TEXT_DIR,
                    filename.replace(".pdf", ".txt")
                )
                if not file_io.file_exists(txt_path):
                    self.extract_pdf(full_path, txt_path)
                else:
                    self.logger_pdf.info(f"Skipping (already extracted): {filename}")

            # DOCX
            elif mime_scanner.is_docx(filename):
                txt_path = os.path.join(
                    config.ATTACHMENTS_TEXT_DIR,
                    filename.replace(".docx", ".txt")
                )
                if not file_io.file_exists(txt_path):
                    self.extract_docx(full_path, txt_path)
                else:
                    self.logger_docs.info(f"Skipping (already extracted): {filename}")

            # XLSX
            elif mime_scanner.is_xlsx(filename):
                self.extract_xlsx(full_path)

        self.logger_pdf.section("PDF EXTRACTION COMPLETE")
        self.logger_docs.section("DOCUMENT EXTRACTION COMPLETE")
