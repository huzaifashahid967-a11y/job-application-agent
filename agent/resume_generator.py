from agent.llm import chat
from prompts.resume_prompt import RESUME_PROMPT


def generate_resume(job_description, cv_context):

    messages = [
        {
            "role": "system",
            "content": RESUME_PROMPT
        },
        {
            "role": "user",
            "content": f"""
JOB DESCRIPTION:

{job_description}


CANDIDATE PROFILE:

{cv_context}


Generate the tailored resume.
"""
        }
    ]

    response = chat(messages)

    return response.content