from db import get_connection


conn = get_connection()
cursor = conn.cursor()


cursor.execute(
    "SELECT * FROM applications"
)


applications = cursor.fetchall()


for application in applications:
    print(application)


conn.close()