from crewai import Task
from agents.auth_agent import auth_agent

def create_auth_task(username):

    return Task(

        description=f"""
        Authenticate the customer.

        Username:
        {username}

        Verify that the customer is allowed to continue.
        """,

        expected_output="""
        Authentication successful
        or
        Authentication failed.
        """,

        agent=auth_agent
    )