"""
Email Processor Setup
"""

from setuptools import setup, find_packages

setup(
    name="email-processor",
    version="1.0.0",
    description="Unified EML file processing: parsing, cleaning, renaming, and document extraction",
    author="Email Parser",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        "documents": [
            "python-docx>=0.8.11",
            "pandas>=1.3.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "email-processor=email_processor.main:main",
        ]
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
