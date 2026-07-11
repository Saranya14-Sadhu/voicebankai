from crewai import Crew
from agents.scheme_agent import scheme_agent
from tasks.scheme_task import create_scheme_task

def run_scheme_crew(question: str, schemes_data: str) -> str:
    """
    Executes the Government Scheme crew.
    """
    crew = Crew(
        agents=[scheme_agent],
        tasks=[create_scheme_task(question, schemes_data)],
        verbose=True
    )
    result = crew.kickoff()
    return str(result)