# Automation Scripts

A collection of Python automation scripts for various tasks.

## Scripts

- **recursive_installer.py** - Runs a Python script recursively with venv support and automatic dependency installation
- **autodecrypt_financial_pdfs.py** - Decrypt password-protected PDFs with a given password
- **auto_install.py** - Automated installation utility
- **classifier.py** - Classification utility
- **brute_pass.py** - Password brute force utility
- **x_notify.py** - Notification system
- **show_email_notifications.py** - Email notification display utility
- **delete_useless.py** - Cleanup utility
- **youtube_transcript_from_api.py** - Retrieve YouTube video transcripts
- **scrape_twitter_based_on_keyword_with_api.py** - Twitter keyword search

## Setup

### Prerequisites
- Python 3.7+
- pip

### Installation

1. Clone or download the repository
2. Navigate to the directory
3. Create a virtual environment (optional):
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Requirements

All dependencies are listed in `requirements.txt`:

- **PyPDF2** - For decrypting password-protected PDFs
- **google-api-python-client** - YouTube API access
- **youtube-transcript-api** - YouTube transcript retrieval

Some scripts may have additional dependencies - check individual script documentation.

## Usage

### Using recursive_installer.py

Run any script with automatic venv setup and dependency installation:

```bash
python recursive_installer.py <script_name.py> [venv_path] [requirements_file]
```

Examples:
```bash
# Basic usage
python recursive_installer.py classifier.py

# Custom venv path and requirements
python recursive_installer.py auto_install.py ./venv ./requirements.txt

# From different directory
python automation/recursive_installer.py rag_ai/book_ai_backend.py
```

### Using autodecrypt_financial_pdfs.py

Decrypt password-protected PDFs. Decrypted files replace originals in the same location by default.

**Set default directories (optional):**
```bash
export PDF_INPUT_DIR=/path/to/your/pdfs
export PDF_OUTPUT_DIR=/path/to/output
export PDF_PASSWORD=yourdefaultpassword
```

**Then run without arguments:**
```bash
python autodecrypt_financial_pdfs.py
```

**Or use command line arguments (override environment variables):**
```bash
# Single PDF file (replaces original)
python autodecrypt_financial_pdfs.py document.pdf mypassword

# All PDFs in a directory (replaces originals in place)
python autodecrypt_financial_pdfs.py ./pdfs mypassword

# Save to custom output directory (keeps originals)
python autodecrypt_financial_pdfs.py ./pdfs mypassword ./output

# Recursively search subdirectories
python autodecrypt_financial_pdfs.py ./pdfs mypassword --recursive
```

**Note:** By default, decrypted PDFs replace the originals. Use an output directory to keep originals.

## Notes

- Each script should be self-contained or have its dependencies listed in `requirements.txt`
- The recursive_installer automatically creates a venv if it doesn't exist
- Paths are resolved relative to the target script's directory
