import speech_recognition as sr
import webbrowser
import sounddevice as sd
import numpy as np
import time
import os
import requests
import wikipedia
from gtts import gTTS
import playsound
import music_library 


# Initialize recognizer
recognizer = sr.Recognizer()
newsapi = "ab32219b589a42d29e2724d81e723575"  


# Speak function (gTTS + safe playsound)
def speak(text):
    print("Jarvis:", text)
    try:
        tts = gTTS(text=text, lang='en')
        filename = "response.mp3"
        tts.save(filename)

        # Safe playback
        playsound.playsound(filename, block=True)

        time.sleep(0.3)
        if os.path.exists(filename):
            os.remove(filename)

    except Exception as e:
        print("Speech Error:", e)


#Internet check
def is_connected():
    try:
        requests.get("https://www.google.com", timeout=2)
        return True
    except:
        return False


#Command processing
def processCommand(command):
    command = command.lower()

    if "open google" in command:
        speak("Opening Google, sir.")
        webbrowser.open("https://google.com")

    elif "open youtube" in command:
        speak("Opening YouTube, sir.")
        webbrowser.open("https://youtube.com")

    elif "open facebook" in command:
        speak("Opening Facebook, sir.")
        webbrowser.open("https://facebook.com")

    elif "open whatsapp" in command:
        speak("Opening WhatsApp, sir.")
        try:
            os.system("start whatsapp://")
        except Exception:
            speak("WhatsApp not found, sir.")

    elif "who is" in command or "tell me about" in command or "what is" in command:
        try:
            speak("Searching Wikipedia, sir.")
            query = command.replace("jarvis", "").replace("who is", "").replace("tell me about", "").replace("what is", "").strip()
            result = wikipedia.summary(query, sentences=2)
            print(result)
            speak(result)
        except wikipedia.exceptions.DisambiguationError:
            speak("There are multiple results for that, sir. Please be more specific.")
        except wikipedia.exceptions.PageError:
            speak("Sorry sir, I couldn't find any information on that topic.")
        except Exception as e:
            print("Wikipedia Error:", e)
            speak("Something went wrong while searching Wikipedia.")

    elif command.startswith("play"):
        song = command.replace("play", "").strip()
        found = False
        for key in music_library.music:
            if song in key.lower():
                speak(f"Playing {key}, sir.")
                webbrowser.open(music_library.music[key])
                found = True
                break
        if not found:
            speak(f"Sorry sir, I don't have {song} in my music library.")

    elif "news" in command:
        if is_connected():
            try:
                r = requests.get(f"https://newsapi.org/v2/top-headlines?country=in&apiKey={newsapi}")
                if r.status_code == 200:
                    data = r.json()
                    articles = data.get('articles', [])
                    speak("Here are the top headlines.")
                    for article in articles[:5]:
                        speak(article['title'])
                else:
                    speak("Sorry sir, I couldn't fetch the news right now.")
            except Exception as e:
                speak("Sorry sir, something went wrong fetching the news.")
                print("News Error:", e)
        else:
            speak("No internet connection, sir.")

    elif any(word in command for word in ["exit", "stop", "goodbye", "bye"]):
        speak("Goodbye sir.")
        exit()

    else:
        speak("Sorry sir, I didn't understand that command.")


#Listen function (sounddevice + Google Speech)
def listen_with_sounddevice(duration=4, fs=16000):
    print("Listening for command...")
    try:
        recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype=np.int16)
        sd.wait()
        audio_bytes = recording.tobytes()
        audio_data = sr.AudioData(audio_bytes, fs, 2)
        command = recognizer.recognize_google(audio_data)
        print("You said:", command)
        return command.lower()
    except sr.UnknownValueError:
        print("Could not understand audio.")
        return None
    except Exception as e:
        print("Error:", e)
        return None


#Main loop
if __name__ == "__main__":
    speak("Jarvis online and ready, sir.")

    while True:
        command = listen_with_sounddevice(duration=3)

        if command and "jarvis" in command:
            clean_command = command.replace("jarvis", "").strip()
            if clean_command:
                processCommand(clean_command)
            else:
                speak("Yes sir, what should I do?")
        elif command:
            print("Waiting for wake word 'Jarvis'...")
