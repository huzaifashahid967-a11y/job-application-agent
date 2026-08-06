import json

from agent.llm import chat
from agent.prompts import SYSTEM_PROMPT


class Agent:

    def think(self, question):

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": question,
            },
        ]

        response = chat(messages)

        return response.content