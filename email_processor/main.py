"""Main entry point: run the email processing pipeline."""

import argparse
from . import config, pipeline


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Email Processing Pipeline: parse, clean, extract, and rename .eml files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m email_processor
  python -m email_processor --input samples --output output
  python -m email_processor --skip-rename
  python -m email_processor --skip-documents
  python -m email_processor --clean-output
        """
    )

    parser.add_argument(
        "--input", "-i",
        default=config.INPUT_DIR,
        help=f"Input directory with .eml files (default: {config.INPUT_DIR})"
    )

    parser.add_argument(
        "--output", "-o",
        default=config.OUTPUT_DIR,
        help=f"Output directory (default: {config.OUTPUT_DIR})"
    )

    parser.add_argument(
        "--skip-rename",
        action="store_true",
        help="Skip email renaming step"
    )

    parser.add_argument(
        "--skip-documents",
        action="store_true",
        help="Skip document extraction step (PDF, DOCX, XLSX)"
    )

    parser.add_argument(
        "--clean-output",
        action="store_true",
        help="Delete all prior output (attachments, attachments_text, renamed_emails) before running"
    )

    args = parser.parse_args()

    pipe = pipeline.EmailProcessingPipeline(
        input_dir=args.input,
        output_dir=args.output
    )

    pipe.run(
        skip_rename=args.skip_rename,
        skip_documents=args.skip_documents,
        clean_output=args.clean_output
    )


if __name__ == "__main__":
    main()
