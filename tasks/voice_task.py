from crewai import Task
from agents.voice_agent import voice_agent

def create_voice_task(text_response: str) -> Task:
    return Task(
        description=f"""
        Analyze the following text response:
        "{text_response}"
        
        Task:
        Rewrite this text so that it reads like natural, spoken speech.
        Rules:
        - Convert tables or bullets into smooth narrative sentences.
        - Avoid technical markers, asterisk symbols, or weird characters.
        - Keep it very concise (2-3 sentences max) so that TTS doesn't take too long to speak.
        """,
        expected_output="A clean, conversational, speech-friendly text.",
        agent=voice_agent
    )
