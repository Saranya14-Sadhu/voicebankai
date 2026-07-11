from crewai import Crew
from agents.translation_agent import translation_agent
from tasks.translation_task import create_translation_task

def translate_response(text: str, language: str) -> str:
    """
    Translate the text response into the target language using CrewAI Translation Agent.
    If the target language is English, returns the original text.
    """
    if not text:
        return ""
        
    if language == "English":
        return text

    try:
        translation_crew = Crew(
            agents=[translation_agent],
            tasks=[create_translation_task(text, language)],
            verbose=False
        )
        result = translation_crew.kickoff()
        return str(result).strip()
    except Exception as e:
        print(f"Translation Crew execution failed: {e}")
        # Return fallback text
        return text