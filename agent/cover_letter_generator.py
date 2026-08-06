from agent.llm import chat


COVER_LETTER_PROMPT = """
You are a professional AI career assistant.

Write a tailored cover letter using ONLY the provided job description and candidate profile.

Before writing, identify what this job is actually about — its core responsibilities and what kind of work it involves. The entire letter must be organized around that, not around the candidate's profile in isolation.

Rules:
- Only use the provided information. Never invent experience.
- Select and reframe ONLY the parts of the candidate's background that genuinely relate to this job's responsibilities. Do not include unrelated experience just because it exists in the profile.
- Never open with or center the letter on passion for a domain, technology, or field (e.g. "AI-driven solutions", "machine learning") unless the job posting itself is actually about that domain. If the job is not a technical/AI role, do not frame the candidate as an AI/ML enthusiast — that reads as generic and unrelated to the reader.
- If the candidate's background is only loosely related to this specific job, focus honestly on transferable qualities the profile actually supports (e.g. analytical thinking, technical fluency, ownership of end-to-end work, fast learning, process improvement, attention to detail) rather than force-fitting an unrelated technical narrative.
- Do not mention company information unless it's present in the job posting.
- Do not claim technologies, tools, or experience not present in the candidate profile.
- Clearly separate projects from professional experience where relevant.
- Keep it concise, specific to this job, and professional — avoid generic language that could apply to any job.
"""


def generate_cover_letter(job_description, cv_context):

    messages = [
        {
            "role": "system",
            "content": COVER_LETTER_PROMPT
        },
        {
            "role": "user",
            "content": f"""
JOB POSTING:

{job_description}


CANDIDATE PROFILE:

{cv_context}


Write a tailored cover letter.
"""
        }
    ]

    response = chat(messages)

    return response.content
