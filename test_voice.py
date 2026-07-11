from audio.speech_to_text import listen
from audio.text_to_speech import speak

question = listen()

if question:
    speak(question)
else:
    print("No voice detected.")