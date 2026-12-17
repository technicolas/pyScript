import pyttsx3
import sys
 
def init_engine():
    # Forcer le driver Windows
    engine = pyttsx3.init(driverName='sapi5')
 
    # Essayer de trouver une voix française
    voices = engine.getProperty('voices')
    for v in voices:
        ident = (v.id + " " + v.name).lower()
        if "fr" in ident or "french" in ident:
            engine.setProperty('voice', v.id)
            break
 
    engine.setProperty('rate', 120)
    return engine
 
 
def main():
    # Vérifier si une phrase a été fournie
    if len(sys.argv) < 2:
        print("Usage : python parole.py \"Phrase à prononcer\"")
        sys.exit(1)
 
    # Récupérer la phrase passée en paramètre
    texte = " ".join(sys.argv[1:])
 
    # Initialiser le moteur vocal
    engine = init_engine()
 
    # Prononcer la phrase
    engine.say(texte)
    engine.runAndWait()
    engine.stop()
 
 
if __name__ == "__main__":
    main()