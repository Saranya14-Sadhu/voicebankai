from crewai import Task
from agents.language_agent import language_agent

def create_language_task(text, language):

    return Task(

        description=f"""
Translate the following banking response into {language}.

Text:

{text}

Rules:
1. Translate correctly.
2. Do not change the meaning.
3. Keep numbers exactly the same.
4. Return only the translated sentence.
""",

        expected_output="Translated banking response.",

        agent=language_agent
    )