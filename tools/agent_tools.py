"""
Tool implementations used by AgentExecutor's ReAct loop.

Each tool has the signature `(tool_input: str | None, state: dict) -> str`:
- It reads whatever it needs from `state` (populated by earlier tool calls
  in the same run) and/or from `tool_input` (the argument the LLM chose to
  pass).
- It writes its actual output into `state` (e.g. state["job_description"]),
  rather than returning the full text to the LLM. Only a short summary
  string is returned, which is what gets fed back into the conversation.

This split matters for two reasons: generated resumes/cover letters/job
postings can be thousands of tokens, and echoing all of that back into the
LLM's own context on every step would blow up token usage fast; and the
underlying generation functions (generate_resume, analyze_job_match, etc.)
already return exactly what's needed — the tool wrapper's only job is to
store it and tell the agent "done."

If a tool that depends on earlier state (e.g. generate_resume needs
job_description + cv_context) is called before its dependencies are met,
it returns an error string instead of crashing — the executor feeds that
back to the LLM as a normal tool result, so the agent can course-correct
by calling the missing tool first. This is standard ReAct error handling.
"""

from tools.scrape_job import scrape_job as _scrape_job
from tools.retrieve_cv import retrieve_cv as _retrieve_cv
from agent.cover_letter_generator import generate_cover_letter as _generate_cover_letter
from agent.resume_generator import generate_resume as _generate_resume
from agent.ats_analyzer import analyze_job_match as _analyze_job_match


def tool_scrape_job(tool_input, state):
    job_url = tool_input or state.get("job_url")
    if not job_url:
        return "Error: no job URL available. Cannot scrape."

    text = _scrape_job(job_url)
    state["job_description"] = text
    return f"Scraped job posting successfully ({len(text)} characters extracted)."


def tool_retrieve_cv(tool_input, state):
    query = tool_input or state.get("job_description")
    if not query:
        return "Error: no query available for CV retrieval. Scrape the job posting first."

    chunks = _retrieve_cv(query)
    context = "\n\n".join(chunk["text"] for chunk in chunks)
    state["cv_context"] = context
    return f"Retrieved {len(chunks)} relevant CV/portfolio sections."


def tool_generate_cover_letter(tool_input, state):
    job_description = state.get("job_description")
    cv_context = state.get("cv_context")
    if not job_description or not cv_context:
        return ("Error: missing job_description or cv_context. "
                "Call scrape_job and retrieve_cv first.")

    result = _generate_cover_letter(job_description, cv_context)
    state["cover_letter"] = result
    return "Cover letter drafted successfully."


def tool_generate_resume(tool_input, state):
    job_description = state.get("job_description")
    cv_context = state.get("cv_context")
    if not job_description or not cv_context:
        return ("Error: missing job_description or cv_context. "
                "Call scrape_job and retrieve_cv first.")

    result = _generate_resume(job_description, cv_context)
    state["resume"] = result
    return "Tailored resume drafted successfully."


def tool_analyze_ats(tool_input, state):
    job_description = state.get("job_description")
    cv_context = state.get("cv_context")
    if not job_description or not cv_context:
        return ("Error: missing job_description or cv_context. "
                "Call scrape_job and retrieve_cv first.")

    result = _analyze_job_match(job_description, cv_context)
    state["ats_result"] = result
    return "ATS compatibility analysis complete."
