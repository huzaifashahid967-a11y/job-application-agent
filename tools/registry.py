from tools.agent_tools import (
    tool_scrape_job,
    tool_retrieve_cv,
    tool_generate_cover_letter,
    tool_generate_resume,
    tool_analyze_ats,
)

# Tools available to AgentExecutor's ReAct loop. Each "function" has the
# signature (tool_input, state) -> str — see tools/agent_tools.py for why.
TOOLS = {
    "scrape_job": {
        "name": "scrape_job",
        "description": (
            "Download and extract text from a job posting URL. "
            "input: the job posting URL (optional if already known)."
        ),
        "function": tool_scrape_job,
    },

    "retrieve_cv": {
        "name": "retrieve_cv",
        "description": (
            "Retrieve the most relevant sections of the candidate's CV and "
            "project portfolio via semantic search. "
            "input: a search query, e.g. the job description or a skills summary."
        ),
        "function": tool_retrieve_cv,
    },

    "generate_cover_letter": {
        "name": "generate_cover_letter",
        "description": (
            "Draft a tailored cover letter. Requires the job posting to "
            "already be scraped and the CV already retrieved. input: not needed."
        ),
        "function": tool_generate_cover_letter,
    },

    "generate_resume": {
        "name": "generate_resume",
        "description": (
            "Draft a tailored resume. Requires the job posting to already "
            "be scraped and the CV already retrieved. input: not needed."
        ),
        "function": tool_generate_resume,
    },

    "analyze_ats": {
        "name": "analyze_ats",
        "description": (
            "Run ATS compatibility analysis comparing the job requirements "
            "against the candidate's CV. Requires the job posting to already "
            "be scraped and the CV already retrieved. input: not needed."
        ),
        "function": tool_analyze_ats,
    },
}
