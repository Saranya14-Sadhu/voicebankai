from crewai import Crew
from agents.intent_agent import intent_agent
from tasks.intent_task import create_intent_task

question = input("Ask: ")

crew = Crew(
    agents=[intent_agent],
    tasks=[create_intent_task(question)],
    verbose=True
)

result = crew.kickoff()

print("\nDetected Intent:")
print(result)