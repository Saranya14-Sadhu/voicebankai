from crewai import Crew

from agents.banking_agent import banking_agent
from tasks.banking_task import create_banking_task

from tools.bank import get_balance

username = "saranya"

balance = get_balance(username)

crew = Crew(

    agents=[banking_agent],

    tasks=[
        create_banking_task(
            username,
            "BALANCE",
            f"Balance = ₹{balance}"
        )
    ],

    verbose=True
)

result = crew.kickoff()

print("\nFinal Response:\n")

print(result)