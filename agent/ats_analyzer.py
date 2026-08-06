from agent.llm import chat
from prompts.ats_prompt import ATS_PROMPT


def analyze_job_match(job_description, cv_context):

    messages = [
        {
            "role": "system",
            "content": ATS_PROMPT
        },
        {
            "role": "user",
            "content": f"""
JOB DESCRIPTION:

{job_description}


CANDIDATE PROFILE:

{cv_context}


Analyze the match.
"""
        }
    ]

    response = chat(messages)

    return response.content