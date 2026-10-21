import tkinter as tk
from tkinter import ttk, messagebox

vitesse_calculee = None
allure_calculee = None

def calculer():
    global vitesse_calculee, allure_calculee

    try:
        distance = float(entree_distance.get())

        heures, minutes, secondes = map(
            int,
            entree_temps.get().split(":")
        )

        temps_total_secondes = heures * 3600 + minutes * 60 + secondes

        if distance <= 0 or temps_total_secondes <= 0:
            raise ValueError

        # Vitesse moyenne
        temps_heures = temps_total_secondes / 3600
        vitesse_calculee = distance / temps_heures

        # Allure moyenne
        allure_secondes = temps_total_secondes / distance

        minutes_allure = int(allure_secondes // 60)
        secondes_allure = int(allure_secondes % 60)

        allure_calculee = (
            f"{minutes_allure} min "
            f"{secondes_allure:02d} s/km"
        )

        resultat.config(
            text=(
                f"Vitesse moyenne : "
                f"{vitesse_calculee:.3f} km/h\n"
                f"Allure moyenne : "
                f"{allure_calculee}"
            ),
            foreground="green"
        )

    except Exception:
        vitesse_calculee = None
        allure_calculee = None

        messagebox.showerror(
                    "Erreur",
                    "Didjou ti, ça n'va nin, hien ça!!\n"
                    "Veuillez saisir :\n"
                    "1. tu dois entrer la distance avec un point comme séparateur entre les unités et les décimales.\n" \
                    "2. le temps au format hr:min:sec (avec les deux points comme séparateur)"
                )

def afficher_resume():
    if vitesse_calculee is None:
        messagebox.showwarning(
            "Attention",
            "Veuillez d'abord calculer la vitesse."
        )
        return

    messagebox.showinfo(
        "Résumé de l'activité",
        f"Distance parcourue : {entree_distance.get()} km\n"
        f"Durée : {entree_temps.get()}\n"
        f"Vitesse moyenne : {vitesse_calculee:.3f} km/h\n"
        f"Allure moyenne : {allure_calculee}"
    )

# Fenêtre principale
fenetre = tk.Tk()
fenetre.title("Calcul vitesse moyenne")
fenetre.geometry("420x310")
fenetre.resizable(False, False)

# Cadre principal
cadre = ttk.Frame(fenetre, padding=15)
cadre.pack(fill="both", expand=True)

# Distance
ttk.Label(
    cadre,
    text="Distance parcourue (km)"
).pack(pady=(0, 5))

entree_distance = ttk.Entry(cadre, width=20)
entree_distance.pack()

# Temps
ttk.Label(
    cadre,
    text="Temps (HH:MM:SS)"
).pack(pady=(10, 5))

entree_temps = ttk.Entry(cadre, width=20)
entree_temps.pack()

# Boutons
ttk.Button(
    cadre,
    text="Calculer",
    command=calculer
).pack(pady=10)

ttk.Button(
    cadre,
    text="Afficher le résumé",
    command=afficher_resume
).pack(pady=5)

# Résultat
resultat = ttk.Label(
    cadre,
    text="",
    font=("Arial", 11, "bold")
)
resultat.pack(pady=15)

# Quitter
ttk.Button(
    cadre,
    text="Quitter",
    command=fenetre.destroy
).pack()

fenetre.mainloop()