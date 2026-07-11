from crewai import Agent
from config.llm import llm

language_agent = Agent(
    role="Language Translation Expert",

    goal="""
    Translate banking responses into the customer's preferred language.
    Always keep the banking information accurate.
    """,

    backstory="""
    You are an AI language translator specialized in
    banking services. You help rural users understand
    banking information in their own language.
    """,

    llm=llm,
    verbose=True
)