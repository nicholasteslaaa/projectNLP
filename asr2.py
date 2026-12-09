import time
import speech_recognition as sr
from main import process_menu

def callback(recognizer, audio_data):
    try:
        text = recognizer.recognize_google(audio_data, language="id-ID")
        process_menu(text)
        print("Tadi kakak bilang: " + text)
    except sr.UnknownValueError:
        pass  
    except sr.RequestError as e:
        print("Error layanan Google Speech: {0}".format(e))

r = sr.Recognizer()
mic = sr.Microphone()

with mic as source:
    print("Kalibrasi kebisingan sekitar...")
    r.adjust_for_ambient_noise(source, duration=1)

stop_listening = r.listen_in_background(mic, callback, phrase_time_limit=5)
print("=== ASR Realtime berjalan! Silakan berbicara (Tekan Ctrl+C untuk berhenti) ===")

try:
    while True:
        time.sleep(0.5)
except KeyboardInterrupt:
    stop_listening(wait_for_stop=False)
    print("\nASR Realtime dihentikan.")