import os
import re
import logging
from datetime import datetime

from config import OUTPUT_DIR, SAVE_OUTPUT_FILES
from agent.executor import AgentExecutor
from agent.llm import chat
from agent.json_utils import extract_json
from agent.cover_letter_generator import generate_cover_letter
from agent.resume_generator import generate_resume
from agent.ats_analyzer import analyze_job_match
from tools.scrape_job import scrape_job
from tools.retrieve_cv import retrieve_cv

from database.models import save_application

logger = logging.getLogger(__name__)

REQUIRED_STATE_KEYS = [
    "job_description", "cv_context", "cover_letter", "resume", "ats_result"
]


def _fill_gaps(state):
    """
    Safety net: if the agent's ReAct loop hit MAX_STEPS, mis-ordered tool
    calls, or otherwise finished without producing everything needed, fill
    in whatever's missing with direct calls to the same underlying
    functions the tools wrap.

    This keeps the endpoint reliable even if the LLM's tool-selection
    reasoning goes wrong on a given run — the primary path is genuinely
    agent-driven (AgentExecutor decides the tool sequence), this is only a
    fallback for what the agent didn't finish, not a replacement for it.
    Any gap filled here is logged, so it's visible when the agent didn't
    complete the task on its own.
    """
    missing = [key for key in REQUIRED_STATE_KEYS if not state.get(key)]
    if missing:
        logger.warning(f"Agent run left gaps, filling deterministically: {missing}")

    if not state.get("job_description"):
        state["job_description"] = scrape_job(state["job_url"])

    if not state.get("cv_context"):
        chunks = retrieve_cv(state["job_description"])
        state["cv_context"] = "\n\n".join(c["text"] for c in chunks)

    if not state.get("cover_letter"):
        state["cover_letter"] = generate_cover_letter(
            state["job_description"], state["cv_context"]
        )

    if not state.get("resume"):
        state["resume"] = generate_resume(
            state["job_description"], state["cv_context"]
        )

    if not state.get("ats_result"):
        state["ats_result"] = analyze_job_match(
            state["job_description"], state["cv_context"]
        )

    return state


def _extract_company_and_title(job_description):
    extract_messages = [
        {
            "role": "system",
            "content": """
You are an information extraction assistant.

Extract the company name and job title from the job posting.

Respond with ONLY a JSON object, no prose, no markdown fences.

Example:

{
    "company": "Anthropic",
    "job_title": "Anthropic Fellows Program"
}

If either value cannot be found, use "Unknown" for that field.
"""
        },
        {
            "role": "user",
            "content": job_description[:4000]
        }
    ]

    raw_content = chat(extract_messages).content
    job_info = extract_json(raw_content)

    if job_info is None:
        # This used to fail silently on every request whose response wasn't
        # perfectly bare JSON (e.g. wrapped in ```json fences, which Groq's
        # models do often) — that's why company/job_title showed "Unknown"
        # for every application. Now it's parsed tolerantly, and a genuine
        # failure is at least visible in the logs instead of silent.
        logger.warning(f"Could not extract company/title from LLM response: {raw_content[:200]!r}")
        return "Unknown", "Unknown"

    return job_info.get("company", "Unknown"), job_info.get("job_title", "Unknown")


def generate_application(job_url, resume_text_override=None, user_id=None):
    # -----------------------------------------------------------------
    # Agent-driven generation: AgentExecutor runs a multi-step ReAct loop,
    # dynamically deciding when to scrape the job, retrieve CV context,
    # and generate the cover letter / resume / ATS analysis, rather than
    # this function calling them in a hardcoded sequence.
    # -----------------------------------------------------------------
    if resume_text_override:
        job_description = scrape_job(job_url)
        cv_context = resume_text_override[:12000]
        state = {
            "job_url": job_url,
            "job_description": job_description,
            "cv_context": cv_context,
            "cover_letter": generate_cover_letter(job_description, cv_context),
            "resume": generate_resume(job_description, cv_context),
            "ats_result": analyze_job_match(job_description, cv_context),
        }
        logger.info("Generated application with uploaded resume context.")
    else:
        executor = AgentExecutor()
        state, steps_log = executor.run(job_url)
        logger.info(f"Agent completed in {len(steps_log)} step(s): "
                    f"{[s.get('tool', s.get('final', s.get('error'))) for s in steps_log]}")

        # Safety net — see _fill_gaps docstring.
        state = _fill_gaps(state)

    job_description = state["job_description"]
    cv_context = state["cv_context"]
    cover_letter = state["cover_letter"]
    resume = state["resume"]
    ats_result = state["ats_result"]

    # -----------------------------
    # Extract company & job title
    # -----------------------------
    company, job_title = _extract_company_and_title(job_description)

    # -----------------------------
    # Parse ATS analysis (now structured JSON — see prompts/ats_prompt.py)
    # -----------------------------
    ats_data = extract_json(ats_result)
    if ats_data is None:
        # LLM didn't follow the JSON format for once — fall back to the old
        # regex so a match score still gets recorded, and log it since this
        # means the frontend will show ats_result as unstructured text too.
        logger.warning(f"ATS analysis wasn't valid JSON, falling back to regex: {ats_result[:200]!r}")
        score_match = re.search(r"match[_ ]?score[:\s]*(\d+)", ats_result, re.IGNORECASE)
        ats_score = int(score_match.group(1)) if score_match else 0
    else:
        ats_score = int(ats_data.get("match_score", 0))

    # -----------------------------
    # Save output file
    # -----------------------------
    output_file = None
    if SAVE_OUTPUT_FILES:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
        output_path = OUTPUT_DIR / f"application_{timestamp}.txt"
        output_file = str(output_path)

        with open(output_path, "w", encoding="utf-8") as file:
            file.write(
                "========== JOB POSTING ==========\n\n"
                + job_description
                + "\n\n========== COVER LETTER ==========\n\n"
                + cover_letter
                + "\n\n========== RESUME ==========\n\n"
                + resume
                + "\n\n========== ATS ANALYSIS ==========\n\n"
                + ats_result
            )

    # -----------------------------
    # Save to database
    # -----------------------------
    save_application(
        company=company,
        job_title=job_title,
        job_url=job_url,
        cover_letter=cover_letter,
        resume=resume,
        ats_analysis=ats_result,
        ats_score=ats_score,
        output_file=output_file,
        user_id=user_id
    )

    # -----------------------------
    # Return API response
    # -----------------------------
    return {
        "company": company,
        "job_title": job_title,
        "job_url": job_url,
        "cover_letter": cover_letter,
        "resume": resume,
        "ats_score": ats_score,
        "ats_analysis": ats_result,
        "output_file": output_file
    }
