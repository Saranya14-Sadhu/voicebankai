from crewai import Agent
from config.llm import llm

auth_agent = Agent(
    role="Bank Authentication Officer",

    goal="""
    Verify the customer's identity before allowing access
    to banking services.
    """,

    backstory="""
    You are an experienced bank authentication officer.
    Your responsibility is to make sure only authorized
    customers can access their accounts.
    """,

    llm=llm,

    verbose=True
)