
from fastapi.responses import Response
from io import BytesIO
import zipfile

from app.services.report_generator import generate_analysis_report

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    Form,
    File,
    UploadFile,
    Body
)

from sqlalchemy.orm import Session
from uuid import UUID

from app.database import get_db
from app.models.job import Job
from app.models.user import User
from app.schemas.job import JobCreate, JobResponse

from app.services.resume_parser import extract_resume_text
from app.services.job_matcher import match_resume_with_job
from app.services.ai_analyzer import analyze_resume_with_ai


router = APIRouter(
    prefix="/api/jobs",
    tags=["Jobs"]
)


MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

ALLOWED_EXTENSIONS = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
}


# Create a job
@router.post(
    "/",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED
)
def create_job(
    job_data: JobCreate,
    user_id: UUID,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    new_job = Job(
        user_id=user.id,
        job_title=job_data.job_title,
        company_name=job_data.company_name,
        job_description=job_data.job_description,
        required_skills=job_data.required_skills
    )

    db.add(new_job)
    db.commit()
    db.refresh(new_job)

    return new_job


# Get all jobs for a user
@router.get(
    "/",
    response_model=list[JobResponse]
)
def get_jobs(
    user_id: UUID,
    db: Session = Depends(get_db)
):

    jobs = db.query(Job).filter(
        Job.user_id == user_id
    ).order_by(Job.created_at.desc()).all()

    return jobs


# Validate job description
@router.post("/validate-description")
def validate_job_description(
    job_description: str = Form(
        ...,
        min_length=30,
        max_length=20000
    )
):

    cleaned_description = job_description.strip()

    if not cleaned_description:
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty"
        )

    return {
        "status": "success",
        "message": "Job description received successfully",
        "job_description": cleaned_description
    }


# Match resume with job description using rule-based matching and AI
@router.post("/match")
async def match_resume_with_job_description(
    file: UploadFile = File(...),
    job_description: str = Form(
        ...,
        min_length=30,
        max_length=20000
    )
):

    # Validate resume extension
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

    # Read resume into memory
    file_contents = await file.read()

    file_size = len(file_contents)

    if file_size == 0:
        raise HTTPException(
            status_code=400,
            detail="Resume file cannot be empty"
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

                if not required_files.issubset(
                    set(docx_file.namelist())
                ):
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
        resume_text = extract_resume_text(
            file_contents,
            extension
        )

        if not resume_text:
            raise HTTPException(
                status_code=400,
                detail="No readable text found in resume"
            )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Could not read the uploaded resume"
        )

    # Validate job description
    cleaned_description = job_description.strip()

    if len(cleaned_description) < 30:
        raise HTTPException(
            status_code=400,
            detail="Job description must contain at least 30 characters"
        )

    # Rule-based matching
    try:
        result = match_resume_with_job(
            resume_text,
            cleaned_description
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    # Generate AI-powered analysis
    try:
        ai_result = analyze_resume_with_ai(
            resume_text,
            cleaned_description
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI analysis is temporarily unavailable. Please try again later."
        )

    # Return combined analysis without storing user data
    return {
        "filename": filename,
        "file_type": extension.replace(".", ""),
        "file_size_bytes": file_size,

        # Rule-based matching results
        "match_score": result["match_score"],
        "score_type": result["score_type"],
        "score_breakdown": result["score_breakdown"],

        "resume_skills": result["resume_skills"],
        "required_skills": result["required_skills"],
        "mandatory_skills": result["mandatory_skills"],
        "preferred_skills": result["preferred_skills"],
        "matched_skills": result["matched_skills"],
        "missing_skills": result["missing_skills"],

        # AI-powered analysis
        "ai_analysis": ai_result
    }


# Download resume analysis report
@router.post("/download-report")
def download_analysis_report(
    analysis: dict = Body(...)
):

    # Validate analysis data
    required_fields = [
        "filename",
        "match_score",
        "score_type",
        "score_breakdown",
        "resume_skills",
        "required_skills",
        "mandatory_skills",
        "preferred_skills",
        "matched_skills",
        "missing_skills",
        "ai_analysis"
    ]

    for field in required_fields:
        if field not in analysis:
            raise HTTPException(
                status_code=400,
                detail=f"Missing required field: {field}"
            )

    if not isinstance(analysis["ai_analysis"], dict):
        raise HTTPException(
            status_code=400,
            detail="Invalid AI analysis data"
        )

    if not isinstance(analysis["score_breakdown"], dict):
        raise HTTPException(
            status_code=400,
            detail="Invalid score breakdown data"
        )

    # Generate PDF report
    try:
        pdf_bytes = generate_analysis_report(analysis)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not generate PDF report"
        )

    # Return PDF as downloadable attachment
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": (
                'attachment; filename="HireSense_AI_Resume_Analysis.pdf"'
            )
        }
    )
