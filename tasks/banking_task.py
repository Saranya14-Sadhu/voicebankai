from crewai import Task
from agents.banking_agent import banking_agent

def create_banking_task(username, intent, bank_data):

    return Task(

        description=f"""
Customer Username:

{username}

Detected Intent:

{intent}

Database Result:

{bank_data}

Answer the customer politely using ONLY the database information.
Do not create any fake information.
""",

        expected_output="""
A short banking response.
""",

        agent=banking_agent
    )