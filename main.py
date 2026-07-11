from tools.auth import login
from crews.banking_crew import run_banking_crew
from tools.translator import translate_response

from audio.speech_to_text import listen
from audio.text_to_speech import speak

print("=" * 60)
print("      AI Voice Banking Assistant (Terminal Console)")
print("=" * 60)

# ---------------- LOGIN ---------------- #
username = input("Enter Username: ")
password = input("Enter Password: ")

if login(username, password):
    print("\n✅ Login Successful!")

    # ------------- LANGUAGE SELECTION ------------- #
    print("\nChoose Your Preferred Language")
    print("1. English")
    print("2. Telugu")
    print("3. Hindi")

    choice = input("Enter your choice: ")
    if choice == "1":
        language = "English"
    elif choice == "2":
        language = "Telugu"
    elif choice == "3":
        language = "Hindi"
    else:
        print("Invalid choice. Default language is English.")
        language = "English"

    # ------------- MAIN LOOP ------------- #
    while True:
        print("\n==============================")
        print("Choose Input Method")
        print("1. Type")
        print("2. Voice")
        print("==============================")

        input_choice = input("Enter your choice: ")

        # -------- TYPE INPUT -------- #
        if input_choice == "1":
            question = input("\nAsk your banking question (or type 'exit'): ")

        # -------- VOICE INPUT -------- #
        elif input_choice == "2":
            question = listen(language=language)
            if question is None:
                print("Could not recognize your voice. Please try again.")
                continue
        else:
            print("Invalid choice.")
            continue

        # -------- EXIT -------- #
        if question.lower() == "exit":
            print("\nThank you for using VoiceBankAI.")
            speak("Thank you for using Voice Bank A I.", language=language, play_local=True)
            break

        # -------- RUN AI CREW -------- #
        # run_banking_crew returns {"text": detailed_text, "voice": voice_text, "intent": intent}
        crew_response = run_banking_crew(username, question)
        raw_text = crew_response["text"]
        raw_voice = crew_response["voice"]

        # -------- TRANSLATE -------- #
        translated_text = translate_response(raw_text, language)
        translated_voice = translate_response(raw_voice, language)

        # -------- DISPLAY -------- #
        print("\nAssistant:\n")
        print(translated_text)

        # -------- SPEAK -------- #
        speak(translated_voice, language=language, play_local=True)

else:
    print("\n❌ Invalid Username or Password")