import pyttsx3
import argparse


def init_engine(rate=400):
    # Forcer le driver Windows
    engine = pyttsx3.init(driverName='sapi5')

    # Essayer de trouver une voix française
    voices = engine.getProperty('voices')

    for v in voices:
        ident = (v.id + " " + v.name).lower()
        if "fr" in ident or "french" in ident:
            engine.setProperty('voice', v.id)
            break

    # Définir la vitesse de lecture
    engine.setProperty('rate', rate)

    return engine


def main():
    # Gestion des paramètres
    parser = argparse.ArgumentParser(
        description="Lecture vocale d'une phrase sous Windows."
    )

    parser.add_argument(
        "texte",
        nargs="+",
        help="Phrase à prononcer"
    )

    parser.add_argument(
        "--rate",
        type=int,
        default=150,
        help="Vitesse de lecture (défaut : 150)"
    )

    args = parser.parse_args()

    # Reconstituer la phrase
    texte = " ".join(args.texte)

    # Initialiser le moteur vocal
    engine = init_engine(args.rate)

    # Prononcer la phrase
    engine.say(texte)
    engine.runAndWait()
    engine.stop()


if __name__ == "__main__":
    main()


# comment utiliser le fichier:
# python .\text_to_speech_param_text_rate.py "Le texte à lire se trouve ici" --rate 200