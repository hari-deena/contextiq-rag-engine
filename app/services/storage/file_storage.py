import os
import uuid
import aiofiles
from fastapi import UploadFile
from app.core.config import settings

UPLOAD_DIR = settings.UPLOAD_DIR

def sanitize_filename(filename: str) -> str:
    """Prevent path traversal attacks."""
    return os.path.basename(filename)

async def save_file(file: UploadFile) -> str:
    """
    Saves file securely with a unique UUID to prevent overwrites and path traversal.
    Uses streaming to handle large files without consuming excessive RAM.
    """
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # Create a unique filename to avoid collisions and security risks
    unique_id = uuid.uuid4().hex
    original_ext = os.path.splitext(sanitize_filename(file.filename))[1]
    new_filename = f"{unique_id}{original_ext}"
    file_path = os.path.join(UPLOAD_DIR, new_filename)

    # Stream write to disk (memory efficient)
    async with aiofiles.open(file_path, 'wb') as out_file:
        while content := await file.read(1024 * 1024):  # Read in 1MB chunks
            await out_file.write(content)

    return file_path