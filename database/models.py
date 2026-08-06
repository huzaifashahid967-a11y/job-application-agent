from database.db import execute, get_connection


def save_application(
    company,
    job_title,
    job_url,
    cover_letter,
    resume,
    ats_analysis,
    ats_score,
    output_file,
    user_id=None,
    status="Generated"
):

    conn = get_connection()
    cursor = conn.cursor()

    execute(
        cursor,
        """
        INSERT INTO applications
        (
            company,
            job_title,
            job_url,
            cover_letter,
            resume,
            ats_analysis,
            ats_score,
            status,
            output_file,
            user_id
        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            company,
            job_title,
            job_url,
            cover_letter,
            resume,
            ats_analysis,
            ats_score,
            status,
            output_file,
            user_id
        )
    )

    conn.commit()
    conn.close()
