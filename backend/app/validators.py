"""Server-side file validation for uploaded PDF submissions.

Client-side checks (HTML5 accept + JS) are a UX nicety only. These validators
are authoritative and run again on the server before any bytes are persisted.
"""
from __future__ import annotations

import os

from django.conf import settings
from django.core.exceptions import ValidationError

ALLOWED_EXTENSIONS = {".pdf"}
ALLOWED_MIME_TYPES = {"application/pdf", "application/x-pdf", "application/octet-stream"}
PDF_SIGNATURE = b"%PDF-"
HEADER_SCAN_BYTES = 1024


def validate_pdf_upload(uploaded_file) -> None:
    """Raise ``ValidationError`` unless the upload is a plausible PDF <= 5MB."""
    if uploaded_file is None:
        raise ValidationError("A PDF file is required.")

    filename = getattr(uploaded_file, "name", "") or ""
    extension = os.path.splitext(filename)[1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise ValidationError("Only .pdf files are accepted.")

    size = getattr(uploaded_file, "size", 0) or 0
    if size == 0:
        raise ValidationError("The uploaded file is empty.")
    if size > settings.MAX_UPLOAD_SIZE:
        limit_mb = settings.MAX_UPLOAD_SIZE // (1024 * 1024)
        raise ValidationError(f"File is too large. Maximum allowed size is {limit_mb} MB.")

    # Declared MIME type (untrusted, but reject obvious mismatches early).
    content_type = (getattr(uploaded_file, "content_type", "") or "").lower()
    if content_type and content_type not in ALLOWED_MIME_TYPES:
        raise ValidationError("Uploaded file does not look like a PDF document.")

    # Authoritative signature (magic-byte) inspection.
    try:
        position = uploaded_file.tell()
    except (AttributeError, OSError):
        position = None
    try:
        uploaded_file.seek(0)
        header = uploaded_file.read(HEADER_SCAN_BYTES)
    finally:
        if position is not None:
            try:
                uploaded_file.seek(position)
            except (AttributeError, OSError):
                pass

    if PDF_SIGNATURE not in header:
        raise ValidationError("The file content is not a valid PDF (missing %PDF header).")
