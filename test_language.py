from crewai import Crew

from agents.language_agent import language_agent
from tasks.language_task import create_language_task

response = "Your account balance is ₹25000."

crew = Crew(
    agents=[language_agent],
    tasks=[create_language_task(response, "Telugu")],
    verbose=True
)

result = crew.kickoff()

print(result)