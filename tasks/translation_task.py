from crewai import Task
from agents.translation_agent import translation_agent

def create_translation_task(text: str, target_language: str) -> Task:
    """
    Creates a translation task to translate the given text response into Telugu or Hindi.
    """
    return Task(
        description=f"""
        Translate the following text response into {target_language}.
        Text:
        "{text}"
        
        Rules:
        1. Translate naturally and accurately.
        2. Keep numbers, balances, account numbers, and currency symbols (₹) exactly as they are.
        3. Do not change the original financial details.
        4. Return ONLY the translated sentence, without any explanations or introductory phrases.
        """,
        expected_output=f"The text translated into {target_language}.",
        agent=translation_agent
    )
