#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk

# Conversion
GRAINS_PAR_LIVRE = 7000
GRAMMES_PAR_LIVRE = 453.59237

# Couleurs
COULEUR_SOURCE = "#D6EAF8"      # Bleu pastel
COULEUR_RESULTAT = "#FCF3CF"    # Jaune pastel
COULEUR_DEFAUT = "white"

# Boutons
COULEUR_EFFACER = "#FFCC80"
COULEUR_EFFACER_SURVOL = "#FFB74D"

COULEUR_QUITTER = "#EF9A9A"
COULEUR_QUITTER_SURVOL = "#E57373"

# Polices
POLICE = ("Courier New", 14)
POLICE_GRAS = ("Courier New", 14, "bold")


class Convertisseur:

    def __init__(self, root):

        self.root = root
        self.root.title("Convertisseur Grains - Livres - Grammes")
        self.root.resizable(False, False)

        self.mise_a_jour = False

        # Variables
        self.var_grains = tk.StringVar()
        self.var_livres = tk.StringVar()
        self.var_grammes = tk.StringVar()

        # Titre
        tk.Label(
            root,
            text="Convertisseur Grains - Livres - Grammes",
            font=POLICE_GRAS
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            pady=(20, 20),
            sticky="ew"
        )

        # Libellés
        tk.Label(root, text="Grains :", font=POLICE)\
            .grid(row=1, column=0, padx=10, pady=8, sticky="e")

        tk.Label(root, text="Livres :", font=POLICE)\
            .grid(row=2, column=0, padx=10, pady=8, sticky="e")

        tk.Label(root, text="Grammes :", font=POLICE)\
            .grid(row=3, column=0, padx=10, pady=8, sticky="e")

        # Champs de saisie
        self.entree_grains = tk.Entry(
            root,
            textvariable=self.var_grains,
            font=POLICE,
            width=35,
            justify="right",
            bg=COULEUR_DEFAUT
        )

        self.entree_livres = tk.Entry(
            root,
            textvariable=self.var_livres,
            font=POLICE,
            width=35,
            justify="right",
            bg=COULEUR_DEFAUT
        )

        self.entree_grammes = tk.Entry(
            root,
            textvariable=self.var_grammes,
            font=POLICE,
            width=35,
            justify="right",
            bg=COULEUR_DEFAUT
        )

        self.entree_grains.grid(row=1, column=1, padx=10, pady=8)
        self.entree_livres.grid(row=2, column=1, padx=10, pady=8)
        self.entree_grammes.grid(row=3, column=1, padx=10, pady=8)

        # Cadre des boutons
        cadre_boutons = tk.Frame(root)
        cadre_boutons.grid(
            row=4,
            column=0,
            columnspan=2,
            pady=25
        )

        # Bouton Effacer
        self.btn_effacer = tk.Button(
            cadre_boutons,
            text="Effacer",
            command=self.effacer,
            font=POLICE_GRAS,
            bg=COULEUR_EFFACER,
            fg="black",
            activebackground=COULEUR_EFFACER_SURVOL,
            relief="ridge",
            bd=4,
            padx=20,
            pady=10,
            cursor="hand2"
        )

        self.btn_effacer.pack(side="left", padx=15)

        # Bouton Quitter
        self.btn_quitter = tk.Button(
            cadre_boutons,
            text="Quitter",
            command=self.root.destroy,
            font=POLICE_GRAS,
            bg=COULEUR_QUITTER,
            fg="black",
            activebackground=COULEUR_QUITTER_SURVOL,
            relief="ridge",
            bd=4,
            padx=20,
            pady=10,
            cursor="hand2"
        )

        self.btn_quitter.pack(side="left", padx=15)

        # Traces
        self.var_grains.trace_add(
            "write",
            self.depuis_grains
        )

        self.var_livres.trace_add(
            "write",
            self.depuis_livres
        )

        self.var_grammes.trace_add(
            "write",
            self.depuis_grammes
        )

    def formater(self, valeur):
        return f"{valeur:.9f}".rstrip("0").rstrip(".")

    def colorer_champs(self, source):

        self.entree_grains.config(bg=COULEUR_DEFAUT)
        self.entree_livres.config(bg=COULEUR_DEFAUT)
        self.entree_grammes.config(bg=COULEUR_DEFAUT)

        if source == "grains":

            self.entree_grains.config(bg=COULEUR_SOURCE)
            self.entree_livres.config(bg=COULEUR_RESULTAT)
            self.entree_grammes.config(bg=COULEUR_RESULTAT)

        elif source == "livres":

            self.entree_livres.config(bg=COULEUR_SOURCE)
            self.entree_grains.config(bg=COULEUR_RESULTAT)
            self.entree_grammes.config(bg=COULEUR_RESULTAT)

        elif source == "grammes":

            self.entree_grammes.config(bg=COULEUR_SOURCE)
            self.entree_grains.config(bg=COULEUR_RESULTAT)
            self.entree_livres.config(bg=COULEUR_RESULTAT)

    def effacer(self):

        self.mise_a_jour = True

        self.var_grains.set("")
        self.var_livres.set("")
        self.var_grammes.set("")

        self.entree_grains.config(bg=COULEUR_DEFAUT)
        self.entree_livres.config(bg=COULEUR_DEFAUT)
        self.entree_grammes.config(bg=COULEUR_DEFAUT)

        self.mise_a_jour = False

    def depuis_grains(self, *args):

        if self.mise_a_jour:
            return

        texte = self.var_grains.get().strip()

        if not texte:
            return

        try:
            grains = float(texte)

            livres = grains / GRAINS_PAR_LIVRE
            grammes = livres * GRAMMES_PAR_LIVRE

            self.mise_a_jour = True

            self.var_livres.set(self.formater(livres))
            self.var_grammes.set(self.formater(grammes))

            self.colorer_champs("grains")

            self.mise_a_jour = False

        except ValueError:
            pass

    def depuis_livres(self, *args):

        if self.mise_a_jour:
            return

        texte = self.var_livres.get().strip()

        if not texte:
            return

        try:
            livres = float(texte)

            grains = livres * GRAINS_PAR_LIVRE
            grammes = livres * GRAMMES_PAR_LIVRE

            self.mise_a_jour = True

            self.var_grains.set(self.formater(grains))
            self.var_grammes.set(self.formater(grammes))

            self.colorer_champs("livres")

            self.mise_a_jour = False

        except ValueError:
            pass

    def depuis_grammes(self, *args):

        if self.mise_a_jour:
            return

        texte = self.var_grammes.get().strip()

        if not texte:
            return

        try:
            grammes = float(texte)

            livres = grammes / GRAMMES_PAR_LIVRE
            grains = livres * GRAINS_PAR_LIVRE

            self.mise_a_jour = True

            self.var_livres.set(self.formater(livres))
            self.var_grains.set(self.formater(grains))

            self.colorer_champs("grammes")

            self.mise_a_jour = False

        except ValueError:
            pass


if __name__ == "__main__":

    root = tk.Tk()

    largeur = 600
    hauteur = 360

    x = (root.winfo_screenwidth() // 2) - (largeur // 2)
    y = (root.winfo_screenheight() // 2) - (hauteur // 2)

    root.geometry(f"{largeur}x{hauteur}+{x}+{y}")

    Convertisseur(root)

    root.mainloop()