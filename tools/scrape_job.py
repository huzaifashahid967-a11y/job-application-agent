import requests
from bs4 import BeautifulSoup


def scrape_job(url: str):

    headers = {
        "User-Agent":
        "Mozilla/5.0"
    }

    response = requests.get(url, headers=headers, timeout=20)

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    text = soup.get_text(separator="\n")

    lines = []

    for line in text.splitlines():

        line = line.strip()

        if line:
            lines.append(line)

    cleaned = "\n".join(lines)

    return cleaned[:12000]