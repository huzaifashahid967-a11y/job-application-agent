import logging

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
import openai
import requests

from agent.application_generator import generate_application
from api.auth import get_current_user
from database.db import execute, get_connection
from rag.transient_resume import extract_resume_text

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/applications",
    tags=["Applications"]
)


@router.get("/")
def get_applications(user=Depends(get_current_user)):

    conn = get_connection()
    cursor = conn.cursor()

    execute(cursor, """
        SELECT
            id,
            company,
            job_title,
            job_url,
            cover_letter,
            resume,
            ats_analysis,
            ats_score,
            status,
            output_file,
            created_at
        FROM applications
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user["id"],))

    rows = cursor.fetchall()

    conn.close()

    applications = []

    for row in rows:
        applications.append({
            "id": row[0],
            "company": row[1],
            "job_title": row[2],
            "job_url": row[3],
            "cover_letter": row[4],
            "resume": row[5],
            "ats_analysis": row[6],
            "ats_score": row[7],
            "status": row[8],
            "output_file": row[9],
            "created_at": row[10]
        })

    return applications


async def _read_generation_payload(request: Request, job_url: str | None, resume: UploadFile | None):
    content_type = request.headers.get("content-type", "")

    if content_type.startswith("multipart/form-data"):
        if not job_url:
            raise HTTPException(status_code=422, detail="job_url is required.")
        return job_url, resume

    payload = await request.json()
    return payload.get("job_url"), None


@router.post("/generate")
async def create_application(
    request: Request,
    job_url: str | None = Form(default=None),
    resume: UploadFile | None = File(default=None),
    user=Depends(get_current_user),
):
    try:
        requested_job_url, uploaded_resume = await _read_generation_payload(
            request, job_url, resume
        )
        if not requested_job_url:
            raise HTTPException(status_code=422, detail="job_url is required.")

        resume_text_override = None
        if uploaded_resume is not None:
            resume_bytes = await uploaded_resume.read()
            resume_text_override = extract_resume_text(uploaded_resume.filename, resume_bytes)

        return generate_application(requested_job_url, resume_text_override, user_id=user["id"])

    except HTTPException:
        raise

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except requests.exceptions.RequestException as e:
        # Job scraping failed — bad URL, site blocked us, timed out, etc.
        # This is the requester's fault (a bad/unreachable URL), not ours.
        logger.warning(f"Job scrape failed: {e}")
        raise HTTPException(
            status_code=400,
            detail="Couldn't fetch that job posting. Check the URL and try again.",
        )

    except openai.RateLimitError as e:
        # Upstream LLM provider (Groq/OpenAI) quota exceeded.
        logger.warning(f"LLM rate limit hit: {e}")
        raise HTTPException(
            status_code=429,
            detail="The AI provider's rate limit was reached. Try again shortly, "
                   "or switch models/accounts in the backend config.",
        )

    except (openai.APIConnectionError, openai.APIError) as e:
        # LLM provider unreachable or returned an error on its end.
        logger.error(f"LLM API error: {e}")
        raise HTTPException(
            status_code=502,
            detail="The AI provider is unavailable right now. Please try again.",
        )

    except Exception as e:
        # Anything unexpected (bad tool JSON, missing data, etc.). Logged
        # in full server-side; the client gets a safe, generic message
        # rather than a raw traceback.
        logger.exception(f"Unexpected error generating application: {e}")
        raise HTTPException(
            status_code=500,
            detail="Something went wrong generating this application. Please try again.",
        )
