from crewai import Task
from agents.security_agent import security_agent

def create_security_task(logged_in_user: str, target_user: str, question: str) -> Task:
    return Task(
        description=f"""
        Analyze the request from the user.
        Logged-in User: {logged_in_user}
        Target User of query: {target_user}
        User Question: "{question}"
        
        Task:
        Verify if the logged-in user is trying to access someone else's account.
        If Logged-in User matches Target User, output: "AUTHORIZED".
        If Logged-in User DOES NOT match Target User, or if the question asks to show details of another user, output: "DENIED".
        """,
        expected_output="Either 'AUTHORIZED' or 'DENIED'.",
        agent=security_agent
    )
