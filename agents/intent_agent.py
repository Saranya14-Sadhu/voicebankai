from crewai import Agent
from config.llm import llm

intent_agent = Agent(
    role="Intent Detection Agent",

    goal="""
    Understand what banking service
    the customer is requesting.
    """,

    backstory="""
    You are an intelligent banking assistant.
    You analyze customer questions and identify
    the correct banking intent.
    """,

    llm=llm,

    verbose=True
)