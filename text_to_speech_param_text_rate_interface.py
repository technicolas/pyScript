"""Synthese vocale Windows SAPI5 avec interface Tkinter."""
import argparse
import queue
import re
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

import pyttsx3

RATE_MIN, RATE_MAX, RATE_DEFAULT = 80, 500, 150
BG, PANEL, FIELD, FG = "#181818", "#252525", "#303030", "#FFFFFF"
BLUE, GREEN, ORANGE, RED = "#3498DB", "#27AE60", "#E67E22", "#E74C3C"


def voix_francaise(voix):
    """Selection selon langue SAPI5 ou nom, sans faux positif sur 'fr'."""
    parts = [str(voix.id), str(voix.name)]
    parts.extend(str(x) for x in (getattr(voix, "languages", None) or []))
    ident = " ".join(parts).lower()
    return bool(re.search(r"french|fran[çc]ais|fr[-_]fr|fr[-_]be|fr[-_]ca|fr[-_]ch|0x40c|0x80c|0xc0c|0x100c", ident))


class TravailVocal(threading.Thread):
    def __init__(self, commandes, evenements):
        super().__init__(daemon=True)
        self.commandes = commandes
        self.evenements = evenements
        self.actif = True
        self.identifiant = None
        self.compteur = 0

    def fin_lecture(self, name, completed):
        if name == self.identifiant:
            self.identifiant = None
            self.evenements.put(("fini", completed))

    def erreur_lecture(self, name, exception):
        if name == self.identifiant:
            self.identifiant = None
            self.evenements.put(("erreur", str(exception)))

    def traiter(self, moteur, commande):
        action = commande[0]
        if action == "quitter":
            self.identifiant = None
            self.actif = False
            moteur.stop()
        elif action == "stop":
            self.identifiant = None
            moteur.stop()
            self.evenements.put(("arrete",))
        elif action == "lire":
            _, texte, vitesse, voix_id = commande
            self.identifiant = None
            moteur.stop()
            if voix_id:
                moteur.setProperty("voice", voix_id)
            moteur.setProperty("rate", vitesse)
            self.compteur += 1
            self.identifiant = str(self.compteur)
            moteur.say(texte, name=self.identifiant)

    def run(self):
        moteur = None
        boucle_demarre = False
        pythoncom = None
        com_initialise = False
        try:
            import pythoncom
            pythoncom.CoInitialize()
            com_initialise = True
            moteur = pyttsx3.init(driverName="sapi5")
            moteur.connect("finished-utterance", self.fin_lecture)
            moteur.connect("error", self.erreur_lecture)
            voix = moteur.getProperty("voices")
            liste = [(v.name, v.id) for v in voix]
            prefere = next((v.id for v in voix if voix_francaise(v)), None)
            if prefere:
                moteur.setProperty("voice", prefere)
            moteur.startLoop(False)
            boucle_demarre = True
            self.evenements.put(("pret", liste, prefere))

            while self.actif:
                # Executer rapidement les commandes en attente, y compris Stop.
                try:
                    while self.actif:
                        self.traiter(moteur, self.commandes.get_nowait())
                except queue.Empty:
                    pass
                if self.actif:
                    moteur.iterate()  # traite egalement les messages COM de SAPI5
                    time.sleep(0.02)
        except Exception as exc:
            self.evenements.put(("erreur_fatale", str(exc)))
        finally:
            if moteur is not None:
                try:
                    moteur.stop()
                    if boucle_demarre:
                        moteur.endLoop()
                except Exception:
                    pass
            moteur = None
            if com_initialise:
                pythoncom.CoUninitialize()
            self.evenements.put(("ferme",))


class Application:
    def __init__(self, root, texte, vitesse):
        self.root = root
        root.title("Synthese vocale")
        root.geometry("730x550")
        root.minsize(480, 440)
        root.configure(bg=BG)
        self.vitesse = tk.IntVar(value=vitesse)
        self.commandes = queue.Queue()
        self.evenements = queue.Queue()
        self.voix_ids = []
        self.pret = False
        self.parle = False
        self.fermeture = False
        self.construire()
        self.texte.insert("1.0", texte)
        self.travail = TravailVocal(self.commandes, self.evenements)
        self.travail.start()
        root.protocol("WM_DELETE_WINDOW", self.quitter)
        root.after(80, self.verifier)

    def bouton(self, parent, titre, couleur, action):
        return tk.Button(parent, text=titre, command=action, font=("Segoe UI", 10, "bold"),
                         bg=couleur, fg="white", activeforeground="white",
                         relief="flat", padx=10, pady=9, cursor="hand2")

    def construire(self):
        tk.Label(self.root, text="SYNTHÈSE VOCALE", bg=BG, fg=FG,
                 font=("Segoe UI", 20, "bold")).pack(pady=(18, 3))
        tk.Label(self.root, text="Votre texte prend la parole", bg=BG,
                 fg="#AAAAAA", font=("Segoe UI", 10)).pack(pady=(0, 12))
        carte = tk.Frame(self.root, bg=PANEL)
        carte.pack(fill="both", expand=True, padx=20, pady=5)
        tk.Label(carte, text="Texte à prononcer", bg=PANEL, fg=FG,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=15, pady=(13, 5))
        self.texte = tk.Text(carte, wrap="word", height=7, undo=True,
                             bg=FIELD, fg=FG, insertbackground=FG,
                             font=("Segoe UI", 12), relief="flat", padx=10, pady=10)
        self.texte.pack(fill="both", expand=True, padx=15)
        tk.Label(carte, text="Voix Windows", bg=PANEL, fg=FG,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=15, pady=(12, 5))
        self.choix = ttk.Combobox(carte, state="disabled", font=("Segoe UI", 10))
        self.choix.pack(fill="x", padx=15)
        self.choix.set("Chargement des voix...")
        ligne = tk.Frame(carte, bg=PANEL)
        ligne.pack(fill="x", padx=15, pady=(12, 0))
        tk.Label(ligne, text="Vitesse de lecture", bg=PANEL, fg=FG,
                 font=("Segoe UI", 11, "bold")).pack(side="left")
        self.valeur = tk.Label(ligne, text=str(self.vitesse.get()), bg=PANEL,
                               fg=BLUE, font=("Segoe UI", 12, "bold"))
        self.valeur.pack(side="right")
        tk.Scale(carte, from_=RATE_MIN, to=RATE_MAX, resolution=1,
                 orient="horizontal", variable=self.vitesse, showvalue=False,
                 command=lambda v: self.valeur.config(text=str(int(float(v)))),
                 bg=PANEL, fg=FG, troughcolor="#404040", highlightthickness=0,
                 activebackground=BLUE).pack(fill="x", padx=15)
        boutons = tk.Frame(carte, bg=PANEL)
        boutons.pack(fill="x", padx=10, pady=14)
        for index in range(4):
            boutons.columnconfigure(index, weight=1)
        self.lire_btn = self.bouton(boutons, "▶ Lire", GREEN, self.lire)
        self.stop_btn = self.bouton(boutons, "■ Stop", ORANGE, self.stop)
        self.effacer_btn = self.bouton(boutons, "✖ Effacer", BLUE, self.effacer)
        self.quitter_btn = self.bouton(boutons, "Quitter", RED, self.quitter)
        for i, b in enumerate((self.lire_btn, self.stop_btn, self.effacer_btn, self.quitter_btn)):
            b.grid(row=0, column=i, padx=3, sticky="ew")
        self.etat = tk.Label(self.root, text="● Initialisation...", bg=BG,
                              fg=BLUE, font=("Segoe UI", 10))
        self.etat.pack(pady=(5, 10))
        self.maj_boutons()

    def statut(self, libelle, couleur=GREEN):
        self.etat.config(text="● " + libelle, fg=couleur)

    def maj_boutons(self):
        self.lire_btn.config(state="normal" if self.pret and not self.parle and not self.fermeture else "disabled")
        self.stop_btn.config(state="normal" if self.parle and not self.fermeture else "disabled")

    def lire(self):
        if not self.pret or self.parle or self.fermeture:
            return
        texte = self.texte.get("1.0", "end-1c").strip()
        if not texte:
            messagebox.showwarning("Texte manquant", "Veuillez saisir un texte.")
            return
        index = self.choix.current()
        voix_id = self.voix_ids[index] if 0 <= index < len(self.voix_ids) else None
        self.parle = True
        self.maj_boutons()
        self.statut("Lecture en cours...", BLUE)
        self.commandes.put(("lire", texte, self.vitesse.get(), voix_id))

    def stop(self):
        if self.parle and not self.fermeture:
            self.stop_btn.config(state="disabled")
            self.statut("Arrêt demandé...", ORANGE)
            self.commandes.put(("stop",))

    def effacer(self):
        self.texte.delete("1.0", "end")
        if not self.parle:
            self.statut("Texte effacé")

    def quitter(self):
        if self.fermeture:
            return
        self.fermeture = True
        self.maj_boutons()
        self.quitter_btn.config(state="disabled")
        self.statut("Fermeture du programme...", ORANGE)
        if self.travail.is_alive():
            self.commandes.put(("quitter",))
        else:
            self.root.destroy()

    def verifier(self):
        try:
            while True:
                event = self.evenements.get_nowait()
                action = event[0]
                if action == "pret":
                    voix, prefere = event[1], event[2]
                    self.voix_ids = [id_ for _, id_ in voix]
                    self.choix["values"] = [nom for nom, _ in voix]
                    self.pret = bool(voix)
                    if voix:
                        self.choix.current(self.voix_ids.index(prefere) if prefere in self.voix_ids else 0)
                        self.choix.config(state="readonly")
                        self.statut(f"Prêt : {len(voix)} voix disponibles")
                    else:
                        self.choix.set("Aucune voix disponible")
                        self.statut("Aucune voix disponible", RED)
                elif action in ("fini", "arrete"):
                    self.parle = False
                    if not self.fermeture:
                        complet = action == "fini" and event[1]
                        self.statut("Lecture terminée" if complet else "Lecture interrompue",
                                    GREEN if complet else ORANGE)
                elif action in ("erreur", "erreur_fatale"):
                    self.parle = False
                    if action == "erreur_fatale":
                        self.pret = False
                        self.choix.config(state="disabled")
                    self.statut("Erreur du moteur vocal", RED)
                    if not self.fermeture:
                        messagebox.showerror("Erreur de synthèse vocale", event[1])
                elif action == "ferme":
                    self.pret = False
                    self.parle = False
                    if self.fermeture:
                        self.root.destroy()
                        return
                    self.statut("Moteur vocal arrêté", RED)
                self.maj_boutons()
        except queue.Empty:
            pass
        self.root.after(80, self.verifier)


def main():
    parser = argparse.ArgumentParser(description="Synthèse vocale Windows avec Tkinter")
    parser.add_argument("texte", nargs="*", help="Texte à afficher dans l'interface")
    parser.add_argument("--rate", type=int, default=RATE_DEFAULT,
                        help=f"Vitesse initiale (défaut : {RATE_DEFAULT})")
    args = parser.parse_args()
    vitesse = max(RATE_MIN, min(RATE_MAX, args.rate))
    root = tk.Tk()
    Application(root, " ".join(args.texte), vitesse)
    root.mainloop()


if __name__ == "__main__":
    main()


# Exemples à utiliser dans Powershell:
# -----------------------------------
# python .\text_to_speech_param_text_rate_interface.py "Le texte à lire se trouve ici" --rate 200   -> Avec les deux paramètres
# python .\text_to_speech_param_text_rate_interface.py "Le texte à lire se trouve ici"              -> Avec le paramètre de texte
# python .\text_to_speech_param_text_rate_interface.py  --rate 400                                  -> Avec le paramètre de vitesse


# Eventuellement, ajout du module pyttsx3:
# python -m pip install pyttsx3

