from crewai import Agent
from config.llm import llm

translation_agent = Agent(
    role="Translation Agent",
    goal="""
    Translate banking responses into the customer's preferred language (English, Telugu, Hindi)
    accurately, preserving numbers and financial meanings.
    """,
    backstory="""
    You are an AI language translator specializing in Indian languages (English, Telugu, Hindi)
    and financial/banking services. You help rural users understand banking details.
    """,
    llm=llm,
    verbose=True
)
