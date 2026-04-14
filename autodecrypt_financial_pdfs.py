#!/usr/bin/env python3
"""
Decrypt password-protected PDFs.
Attempts to decrypt PDFs using a provided password.

Environment variables:
    PDF_INPUT_DIR - Default directory to search for PDFs
    PDF_OUTPUT_DIR - Default directory to save decrypted PDFs
    PDF_PASSWORD - Default password (optional, for security use command line)
"""

import os
import sys
from pathlib import Path
import PyPDF2
from typing import List, Tuple


def get_config():
    """Get configuration from environment variables."""
    return {
        'input_dir': os.getenv('PDF_INPUT_DIR'),
        'output_dir': os.getenv('PDF_OUTPUT_DIR'),
        'password': os.getenv('PDF_PASSWORD'),
    }


def decrypt_pdf(pdf_path: str, password: str, output_path: str = None) -> Tuple[bool, str]:
    """
    Decrypt a password-protected PDF.
    
    Args:
        pdf_path: Path to the encrypted PDF
        password: Password to decrypt the PDF
        output_path: Path to save the decrypted PDF (defaults to replacing original file)
    
    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        pdf_path = Path(pdf_path)
        
        if not pdf_path.exists():
            return False, f"PDF not found: {pdf_path}"
        
        if not pdf_path.suffix.lower() == '.pdf':
            return False, f"Not a PDF file: {pdf_path}"
        
        # Open and read the PDF
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            # Check if PDF is encrypted
            if not pdf_reader.is_encrypted:
                return False, f"PDF is not encrypted: {pdf_path}"
            
            # Try to decrypt
            if not pdf_reader.decrypt(password):
                return False, f"Failed to decrypt PDF (wrong password?): {pdf_path}"
            
            # Create output path - replace original by default
            if output_path is None:
                output_path = pdf_path  # Replace in place
            else:
                output_path = Path(output_path)
            
            # Write decrypted PDF
            pdf_writer = PyPDF2.PdfWriter()
            
            # Copy all pages from decrypted reader to writer
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                pdf_writer.add_page(page)
            
            # Write output PDF (replacing original)
            with open(output_path, 'wb') as output_file:
                pdf_writer.write(output_file)
            
            return True, f"Successfully decrypted: {pdf_path.name}"
    
    except Exception as e:
        return False, f"Error decrypting PDF: {str(e)}"


def decrypt_pdfs_in_directory(directory: str, password: str, output_dir: str = None, recursive: bool = False) -> None:
    """
    Decrypt all PDFs in a directory.
    
    Args:
        directory: Directory containing PDFs
        password: Password to decrypt PDFs
        output_dir: Directory to save decrypted PDFs (defaults to same location, replacing originals)
        recursive: Whether to search subdirectories
    """
    directory = Path(directory)
    
    if not directory.exists():
        print(f"Directory not found: {directory}")
        return
    
    # Find PDF files
    if recursive:
        pdf_files = list(directory.rglob('*.pdf'))
    else:
        pdf_files = list(directory.glob('*.pdf'))
    
    if not pdf_files:
        print(f"No PDF files found in {directory}")
        return
    
    print(f"Found {len(pdf_files)} PDF file(s)")
    print("=" * 60)
    
    successful = 0
    failed = 0
    skipped = 0
    
    for pdf_file in pdf_files:
        # By default, decrypt in place (same location, same name)
        # Only use output_dir if explicitly provided
        output_path = None
        if output_dir:
            output_path = str(Path(output_dir) / pdf_file.name)
            Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        success, message = decrypt_pdf(str(pdf_file), password, output_path)
        
        if "not encrypted" in message.lower():
            skipped += 1
            continue
        
        status = "✓" if success else "✗"
        print(f"{status} {pdf_file.name}: {message}")
        
        if success:
            successful += 1
        else:
            failed += 1
    
    print("=" * 60)
    print(f"Results: {successful} successful, {failed} failed, {skipped} skipped (not encrypted)")


def main():
    """Main entry point."""
    config = get_config()
    
    # Use defaults or command line arguments
    path = sys.argv[1] if len(sys.argv) > 1 else config['input_dir']
    password = sys.argv[2] if len(sys.argv) > 2 else config['password']
    output_path = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else config['output_dir']
    recursive = '--recursive' in sys.argv
    
    if not path:
        print("Usage: python autodecrypt_financial_pdfs.py [pdf_or_directory] [password] [output_path] [--recursive]")
        print("\nOr set environment variables:")
        print("  export PDF_INPUT_DIR=/path/to/pdfs")
        print("  export PDF_OUTPUT_DIR=/path/to/output")
        print("  export PDF_PASSWORD=mypassword")
        print("  python autodecrypt_financial_pdfs.py")
        print("\nCommand line arguments override environment variables:")
        print("  python autodecrypt_financial_pdfs.py document.pdf mypassword")
        print("  python autodecrypt_financial_pdfs.py ./pdfs mypassword")
        print("  python autodecrypt_financial_pdfs.py ./pdfs mypassword ./output --recursive")
        sys.exit(1)
    
    if not password:
        print("Error: Password required (provide as argument or set PDF_PASSWORD)")
        sys.exit(1)
    
    path_obj = Path(path)
    
    if path_obj.is_file() and path_obj.suffix.lower() == '.pdf':
        # Single PDF file
        success, message = decrypt_pdf(path, password, output_path)
        print(message)
        sys.exit(0 if success else 1)
    
    elif path_obj.is_dir():
        # Directory of PDFs
        decrypt_pdfs_in_directory(path, password, output_path, recursive)
    
    else:
        print(f"Invalid path: {path}")
        sys.exit(1)


if __name__ == "__main__":
    main()
