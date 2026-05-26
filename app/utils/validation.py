import os
import re
import filetype

from fastapi import UploadFile, HTTPException


# -----------------------------------
# Allowed configurations
# -----------------------------------

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".md"
}

ALLOWED_MIME_TYPES = {
    "application/pdf",
    "text/plain",
    "text/markdown"
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


async def validate_upload_file(file: UploadFile) -> dict:
    """
    Cross-platform enterprise file validation.
    """

    # -----------------------------------
    # 1. Validate filename
    # -----------------------------------
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is missing."
        )

    sanitized_filename = os.path.basename(file.filename)

    # Prevent path traversal / weird chars
    if not re.match(r"^[a-zA-Z0-9._\- ]+$", sanitized_filename):
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    # -----------------------------------
    # 2. Validate extension
    # -----------------------------------
    file_ext = os.path.splitext(
        sanitized_filename
    )[1].lower()

    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported extension: {file_ext}"
        )

    # -----------------------------------
    # 3. Read header bytes
    # -----------------------------------
    file_bytes = await file.read(4096)

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Empty file uploaded."
        )

    await file.seek(0)

    # -----------------------------------
    # 4. Detect file type
    # -----------------------------------
    detected_type = filetype.guess(file_bytes)

    # Special handling for text files
    if detected_type is None:

        # Try UTF-8 decode
        try:
            file_bytes.decode("utf-8")

            if file_ext == ".txt":
                detected_mime = "text/plain"

            elif file_ext == ".md":
                detected_mime = "text/markdown"

            else:
                raise HTTPException(
                    status_code=400,
                    detail="Unknown text file type."
                )

        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Invalid text-based file."
            )

    else:
        detected_mime = detected_type.mime

    # -----------------------------------
    # 5. Validate MIME
    # -----------------------------------
    if detected_mime not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid MIME type: {detected_mime}"
        )

    # -----------------------------------
    # 6. Validate file size
    # -----------------------------------
    file.file.seek(0, os.SEEK_END)

    file_size = file.file.tell()

    file.file.seek(0)

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File exceeds size limit."
        )

    # -----------------------------------
    # 7. Return validated metadata
    # -----------------------------------
    return {
        "filename": sanitized_filename,
        "extension": file_ext,
        "mime_type": detected_mime,
        "size": file_size,
    }