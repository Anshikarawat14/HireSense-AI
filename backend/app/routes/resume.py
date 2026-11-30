
from io import BytesIO
import zipfile

from fastapi import APIRouter, HTTPException, UploadFile, File

from app.services.resume_parser import extract_resume_text


router = APIRouter(
    prefix="/api/resumes",
    tags=["Resumes"]
)


MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

ALLOWED_EXTENSIONS = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
}


@router.post("/extract")
async def extract_resume(file: UploadFile = File(...)):

    # Validate file extension
    filename = file.filename or ""

    extension = (
        "." + filename.rsplit(".", 1)[-1].lower()
        if "." in filename else ""
    )

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are allowed"
        )

    # Validate MIME type
    if file.content_type != ALLOWED_EXTENSIONS[extension]:
        raise HTTPException(
            status_code=400,
            detail="Invalid file type"
        )

    # Read file into memory
    file_contents = await file.read()

    # Validate file size
    file_size = len(file_contents)

    if file_size == 0:
        raise HTTPException(
            status_code=400,
            detail="File cannot be empty"
        )

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size cannot exceed 5 MB"
        )

    # Validate actual file format
    if extension == ".pdf":

        if not file_contents.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file"
            )

    elif extension == ".docx":

        try:
            with zipfile.ZipFile(BytesIO(file_contents)) as docx_file:

                required_files = {
                    "[Content_Types].xml",
                    "word/document.xml"
                }

                if not required_files.issubset(set(docx_file.namelist())):
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid DOCX file"
                    )

        except zipfile.BadZipFile:
            raise HTTPException(
                status_code=400,
                detail="Invalid DOCX file"
            )

    # Extract resume text
    try:
        extracted_text = extract_resume_text(
            file_contents,
            extension
        )

        if not extracted_text:
            raise HTTPException(
                status_code=400,
                detail="No readable text found in resume. Scanned PDFs are not supported yet."
            )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Could not read the uploaded resume."
        )

    # Return extracted text without storing the resume
    return {
        "filename": filename,
        "file_type": extension.replace(".", ""),
        "file_size_bytes": file_size,
        "extracted_text": extracted_text
    }
