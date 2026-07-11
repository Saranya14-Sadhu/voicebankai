from crews.banking_crew import authentication_crew

crew = authentication_crew("saranya")

result = crew.kickoff()

print("\nCrew Output:\n")

print(result)