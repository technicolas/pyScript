import tkinter as tk
from tkinter import messagebox
import pyttsx3
import argparse
import threading
import queue


# ==========================================
# CONFIGURATION
# ==========================================

DEFAULT_RATE = 150

BG = "#181818"
PANEL = "#252525"
TEXT = "#FFFFFF"
ACCENT = "#3498DB"
GREEN = "#27AE60"
RED = "#E74C3C"
GRAY = "#AAAAAA"


# ==========================================
# MOTEUR VOCAL
# ==========================================

def init_engine(rate=DEFAULT_RATE):

    # Driver Windows
    engine = pyttsx3.init(driverName="sapi5")

    # Recherche d'une voix française
    voices = engine.getProperty("voices")

    for v in voices:

        ident = (v.id + " " + v.name).lower()

        if "fr" in ident or "french" in ident:
            engine.setProperty("voice", v.id)
            break

    # Vitesse de lecture
    engine.setProperty("rate", rate)

    return engine


# ==========================================
# APPLICATION TKINTER
# ==========================================

class ParoleApp:

    def __init__(self, root, texte_initial="", rate=150):

        self.root = root

        self.root.title("Synthèse vocale")
        self.root.geometry("700x500")
        self.root.minsize(500, 400)
        self.root.configure(bg=BG)

        self.rate = tk.IntVar(value=rate)

        self.lecture_en_cours = False
        self.resultats = queue.Queue()

        self.creer_interface()

        if texte_initial:
            self.zone_texte.insert("1.0", texte_initial)

        self.root.after(100, self.verifier_resultats)

    # ======================================
    # INTERFACE
    # ======================================

    def creer_interface(self):

        # Titre
        titre = tk.Label(
            self.root,
            text="🔊 SYNTHÈSE VOCALE",
            font=("Segoe UI", 20, "bold"),
            bg=BG,
            fg=TEXT
        )

        titre.pack(pady=(20, 5))

        sous_titre = tk.Label(
            self.root,
            text="Transformez votre texte en parole",
            font=("Segoe UI", 10),
            bg=BG,
            fg=GRAY
        )

        sous_titre.pack(pady=(0, 20))

        # Cadre principal
        cadre = tk.Frame(
            self.root,
            bg=PANEL
        )

        cadre.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=5
        )

        # Label texte
        label_texte = tk.Label(
            cadre,
            text="Texte à prononcer",
            font=("Segoe UI", 11, "bold"),
            bg=PANEL,
            fg=TEXT
        )

        label_texte.pack(
            anchor="w",
            padx=15,
            pady=(15, 5)
        )

        # Zone de texte
        self.zone_texte = tk.Text(
            cadre,
            height=7,
            wrap="word",
            font=("Segoe UI", 12),
            bg="#303030",
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            padx=12,
            pady=12
        )

        self.zone_texte.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=5
        )

        # Cadre vitesse
        cadre_vitesse = tk.Frame(
            cadre,
            bg=PANEL
        )

        cadre_vitesse.pack(
            fill="x",
            padx=15,
            pady=(15, 5)
        )

        tk.Label(
            cadre_vitesse,
            text="Vitesse de lecture",
            font=("Segoe UI", 11, "bold"),
            bg=PANEL,
            fg=TEXT
        ).pack(anchor="w")

        # Affichage vitesse
        self.label_rate = tk.Label(
            cadre_vitesse,
            text=str(self.rate.get()),
            font=("Segoe UI", 12, "bold"),
            bg=PANEL,
            fg=ACCENT
        )

        self.label_rate.pack(anchor="e")

        # Curseur
        self.slider = tk.Scale(
            cadre_vitesse,
            from_=80,
            to=500,
            orient="horizontal",
            variable=self.rate,
            command=self.modifier_vitesse,
            resolution=10,
            showvalue=False,
            bg=PANEL,
            fg=TEXT,
            troughcolor="#404040",
            activebackground=ACCENT,
            highlightthickness=0,
            length=400
        )

        self.slider.pack(fill="x")

        # Boutons
        cadre_boutons = tk.Frame(
            cadre,
            bg=PANEL
        )

        cadre_boutons.pack(pady=20)

        self.bouton_lire = tk.Button(
            cadre_boutons,
            text="▶  Lire",
            font=("Segoe UI", 11, "bold"),
            bg=GREEN,
            fg="white",
            activebackground="#219150",
            activeforeground="white",
            relief="flat",
            padx=25,
            pady=10,
            cursor="hand2",
            command=self.lire_texte
        )

        self.bouton_lire.pack(
            side="left",
            padx=10
        )

        self.bouton_effacer = tk.Button(
            cadre_boutons,
            text="✖  Effacer",
            font=("Segoe UI", 11, "bold"),
            bg=RED,
            fg="white",
            activebackground="#C0392B",
            activeforeground="white",
            relief="flat",
            padx=25,
            pady=10,
            cursor="hand2",
            command=self.effacer_texte
        )

        self.bouton_effacer.pack(
            side="left",
            padx=10
        )

        # Barre d'état
        self.status = tk.Label(
            self.root,
            text="● Prêt",
            font=("Segoe UI", 10),
            bg=BG,
            fg=GREEN
        )

        self.status.pack(pady=12)

    # ======================================
    # MODIFICATION VITESSE
    # ======================================

    def modifier_vitesse(self, valeur):

        self.label_rate.config(
            text=str(int(float(valeur)))
        )

    # ======================================
    # LECTURE TEXTE
    # ======================================

    def lire_texte(self):

        if self.lecture_en_cours:
            return

        texte = self.zone_texte.get(
            "1.0",
            tk.END
        ).strip()

        if not texte:

            messagebox.showwarning(
                "Texte manquant",
                "Veuillez saisir un texte à prononcer."
            )

            return

        vitesse = self.rate.get()

        self.lecture_en_cours = True

        self.bouton_lire.config(
            state="disabled",
            text="Lecture..."
        )

        self.status.config(
            text="● Lecture en cours...",
            fg=ACCENT
        )

        # Thread pour ne pas bloquer Tkinter
        thread = threading.Thread(
            target=self.executer_lecture,
            args=(texte, vitesse),
            daemon=True
        )

        thread.start()

    # ======================================
    # THREAD DE LECTURE
    # ======================================

    def executer_lecture(self, texte, vitesse):

        try:

            engine = init_engine(vitesse)

            engine.say(texte)
            engine.runAndWait()
            engine.stop()

            self.resultats.put(("ok", ""))

        except Exception as e:

            self.resultats.put(("erreur", str(e)))

    # ======================================
    # RÉSULTAT DE LA LECTURE
    # ======================================

    def verifier_resultats(self):

        try:

            while True:

                evenement, message = self.resultats.get_nowait()

                self.lecture_en_cours = False

                self.bouton_lire.config(
                    state="normal",
                    text="▶  Lire"
                )

                if evenement == "ok":

                    self.status.config(
                        text="● Lecture terminée",
                        fg=GREEN
                    )

                else:

                    self.status.config(
                        text="● Erreur de lecture",
                        fg=RED
                    )

                    messagebox.showerror(
                        "Erreur",
                        message
                    )

        except queue.Empty:
            pass

        self.root.after(100, self.verifier_resultats)

    # ======================================
    # EFFACER TEXTE
    # ======================================

    def effacer_texte(self):

        self.zone_texte.delete(
            "1.0",
            tk.END
        )

        self.status.config(
            text="● Texte effacé",
            fg=GREEN
        )


# ==========================================
# PROGRAMME PRINCIPAL
# ==========================================

def main():

    parser = argparse.ArgumentParser(
        description="Synthèse vocale avec interface Tkinter."
    )

    parser.add_argument(
        "texte",
        nargs="*",
        help="Texte initial à afficher"
    )

    parser.add_argument(
        "--rate",
        type=int,
        default=DEFAULT_RATE,
        help="Vitesse de lecture (défaut : 150)"
    )

    args = parser.parse_args()

    texte_initial = " ".join(args.texte)

    vitesse = max(80, min(500, args.rate))

    root = tk.Tk()

    app = ParoleApp(
        root,
        texte_initial,
        vitesse
    )

    root.mainloop()


if __name__ == "__main__":
    main()

# Exemples à utiliser dans Powershell:
# -----------------------------------
# python .\text_to_speech_param_text_rate_interface.py "Le texte à lire se trouve ici" --rate 200   -> Avec les deux paramètres
# python .\text_to_speech_param_text_rate_interface.py "Le texte à lire se trouve ici"              -> Avec le paramètre de texte
# python .\text_to_speech_param_text_rate_interface.py  --rate 400                                  -> Avec le paramètre de vitesse

