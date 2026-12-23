import io
import sys
import zipfile

sys.dont_write_bytecode = True

from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile, status

app = FastAPI()

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

PDF_MAGIC = b"%PDF-"


class FileTooLargeError(ValueError):
    pass


class UnsupportedFileError(TypeError):
    pass

ALLOWED_MIME_TYPES = {
    ".pdf": {"application/pdf"},
    ".docx": {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    },
}


def validate_and_identify_file(
    filename: str | None, content: bytes, content_type: str | None
) -> dict:
    """Validate that the uploaded file is a PDF or Word document.

    Returns local flags identifying the file type, or raises ValueError/TypeError.
    """
    if not filename:
        raise ValueError("Uploaded file must have a filename.")

    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_MIME_TYPES:
        raise UnsupportedFileError("Unsupported file type. Only .pdf and .docx are allowed.")

    if not content:
        raise ValueError("Uploaded file is empty.")

    if len(content) > MAX_FILE_SIZE:
        raise FileTooLargeError(
            f"File exceeds the maximum allowed size of {MAX_FILE_SIZE // (1024 * 1024)} MB."
        )

    # Optional MIME check (allow generic octet-stream from some HTTP clients)
    allowed_mimes = ALLOWED_MIME_TYPES[ext] | {"application/octet-stream", None}
    if content_type not in allowed_mimes:
        raise UnsupportedFileError(
            f"Invalid MIME type '{content_type}' for a '{ext}' file."
        )

    # Local flags to identify file type
    is_pdf = False
    is_word = False

    if ext == ".pdf":
        if not content.startswith(PDF_MAGIC):
            raise UnsupportedFileError("File content does not match a valid PDF signature.")
        is_pdf = True

    elif ext == ".docx":
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as zf:
                if "word/document.xml" not in zf.namelist():
                    raise UnsupportedFileError(
                        "File content is not a valid Word (.docx) document."
                    )
        except zipfile.BadZipFile as exc:
            raise UnsupportedFileError("Corrupted or invalid .docx file.") from exc
        is_word = True

    return {
        "is_pdf": is_pdf,
        "is_word": is_word,
        "file_type": "pdf" if is_pdf else "word",
    }


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    try:
        # Read up to MAX_FILE_SIZE + 1 bytes so the shared validator can enforce the limit.
        content = await file.read(MAX_FILE_SIZE + 1)

        # Validate file and get classification flags
        file_info = validate_and_identify_file(
            filename=file.filename,
            content=content,
            content_type=file.content_type,
        )

        # Local flags you can branch on for downstream processing
        is_pdf: bool = file_info["is_pdf"]
        is_word: bool = file_info["is_word"]

        # Strip any directory traversal characters from the filename
        safe_name = Path(file.filename).name

        if is_pdf:
            # Put PDF-specific processing here
            message = "PDF file uploaded and validated successfully."
        elif is_word:
            # Put Word-specific processing here
            message = "Word file uploaded and validated successfully."
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not determine uploaded file type.",
            )

        return {
            "message": message,
            "filename": safe_name,
            "file_type": file_info["file_type"],
            "is_pdf": is_pdf,
            "is_word": is_word,
            "size_bytes": len(content),
        }

    except FileTooLargeError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    except UnsupportedFileError as exc:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=str(exc),
        ) from exc
    except TypeError as exc:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except HTTPException:
        raise
    except OSError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process uploaded file: {exc}",
        ) from exc
    finally:
        await file.close()