#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
videotex.py — petite boîte à outils Vidéotex (Minitel) sans dépendance.

But :
  - construire des pages Vidéotex (octets bruts) : texte, couleurs, positionnement ;
  - encoder le mode semi-graphique mosaïque (base du convertisseur d'image) ;
  - générer le "HELLO WORLD" du MVP (fichier .vdt + base64 pour MiniPavi).

Réfs : ../docs/03-videotex-spec.md (STUM1B, PyMinitel/ImageMinitel, Anto80, Zigazou).

Usage :
    python3 videotex.py hello          # écrit ../hello-world/hello.vdt et affiche le base64
    python3 videotex.py image in.png   # (si Pillow installé) écrit out.vdt converti
"""

import base64
import sys

# --- Codes de contrôle (cf docs/03) ---------------------------------------
ESC = b"\x1b"
SO  = b"\x0e"   # passage semi-graphique (G1)
SI  = b"\x0f"   # passage alphanumerique (G0)
FF  = b"\x0c"   # efface l'ecran + curseur home
RS  = b"\x1e"   # curseur home
US  = b"\x1f"   # prefixe positionnement curseur
REP = b"\x12"   # repetition du dernier caractere
SS2 = b"\x19"   # acces jeu G2 (accents)

# --- Couleurs (index 0..7), ordre Teletel ---------------------------------
NOIR, ROUGE, VERT, JAUNE, BLEU, MAGENTA, CYAN, BLANC = range(8)

# --- Attributs ------------------------------------------------------------
CLIGNOTE       = ESC + b"\x48"
FIXE           = ESC + b"\x49"
TAILLE_NORMALE = ESC + b"\x4c"
DOUBLE_HAUTEUR = ESC + b"\x4d"
DOUBLE_LARGEUR = ESC + b"\x4e"
DOUBLE_TAILLE  = ESC + b"\x4f"
INVERSION      = ESC + b"\x5d"
FOND_NORMAL    = ESC + b"\x5c"
DISJOINT       = ESC + b"\x5a"   # mosaique disjointe (lignage)
CONTIGU        = ESC + b"\x59"


def couleur_texte(idx):
    """Couleur d'avant-plan (forme/texte)."""
    return ESC + bytes([0x40 + (idx & 7)])


def couleur_fond(idx):
    """Couleur de fond."""
    return ESC + bytes([0x50 + (idx & 7)])


def position(ligne, colonne):
    """Positionne le curseur. ligne 1..24, colonne 1..40."""
    return US + bytes([0x40 + ligne, 0x40 + colonne])


def repete(n):
    """Repete le dernier caractere n fois (0..63)."""
    return REP + bytes([0x40 + (n & 0x3F)])


# --- Texte avec accents francais (jeu G2 via SS2) -------------------------
_ACCENTS = {
    "à": b"\x41a", "è": b"\x41e", "ù": b"\x41u",
    "é": b"\x42e",
    "â": b"\x43a", "ê": b"\x43e", "î": b"\x43i", "ô": b"\x43o", "û": b"\x43u",
    "ë": b"\x48e", "ï": b"\x48i", "ü": b"\x48u",
    "ç": b"\x4bc",
    "°": b"\x30", "£": b"\x23", "§": b"\x27",
}


def texte(s):
    """Encode une chaine en Videotex G0 (gere les accents FR courants)."""
    out = bytearray()
    for ch in s:
        if ch in _ACCENTS:
            out += SS2 + _ACCENTS[ch]
        else:
            b = ch.encode("ascii", "replace")
            out += b
    return bytes(out)


# --- Mosaique semi-graphique ---------------------------------------------
def mosaique(p1, p2, p3, p4, p5, p6):
    """6 pseudo-pixels (booleens) -> 1 octet mosaique.

        p1 p2
        p3 p4
        p5 p6
    """
    b = (bool(p1) * 1 + bool(p2) * 2 + bool(p3) * 4
         + bool(p4) * 8 + bool(p5) * 16 + bool(p6) * 32)
    code = 0x20 | (b & 0x1F) | ((b & 0x20) << 1)
    return bytes([code])


def mosaique_depuis_bloc(bloc):
    """bloc = [[a,b],[c,d],[e,f]] (3 lignes x 2 colonnes) de booleens."""
    return mosaique(bloc[0][0], bloc[0][1],
                    bloc[1][0], bloc[1][1],
                    bloc[2][0], bloc[2][1])


# =========================================================================
#  Page HELLO WORLD (le MVP)
# =========================================================================
def page_hello():
    """Construit la page Videotex du Hello World."""
    out = bytearray()
    out += FF                                   # ecran propre

    # Cadre semi-graphique simple en haut
    out += position(2, 11)
    out += SO + couleur_texte(BLEU)
    out += mosaique(1, 1, 1, 1, 1, 1) * 20      # bande pleine
    out += SI

    # Titre, double taille, jaune
    out += position(6, 13)
    out += couleur_texte(JAUNE) + DOUBLE_TAILLE
    out += texte("HELLO")

    out += position(9, 13)
    out += couleur_texte(CYAN) + DOUBLE_TAILLE
    out += texte("WORLD")

    # Sous-titre clignotant blanc
    out += position(13, 9)
    out += TAILLE_NORMALE + couleur_texte(BLANC) + CLIGNOTE
    out += texte("Mon premier site Minitel")
    out += FIXE

    out += position(15, 7)
    out += couleur_texte(VERT)
    out += texte("via MiniPavi - 40x24 caracteres")

    # Bande basse
    out += position(20, 11)
    out += SO + couleur_texte(MAGENTA)
    out += mosaique(1, 1, 1, 1, 1, 1) * 20
    out += SI

    out += position(23, 4)
    out += couleur_texte(BLANC)
    out += texte("Tapez ENVOI pour recommencer")

    return bytes(out)


# =========================================================================
#  Conversion d'image (v0 : seuil N&B). Necessite Pillow (PIL).
# =========================================================================
def image_vers_videotex(chemin, seuil=128, colonnes=40, lignes=24):
    """Convertit une image en Videotex semi-graphique N&B (v0, seuil simple).

    Retourne les octets Videotex. A enrichir (couleur + tramage) en s'inspirant
    de PyMinitel/ImageMinitel.
    """
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit("Pillow requis pour la conversion d'image : pip install pillow")

    larg, haut = colonnes * 2, lignes * 3
    img = Image.open(chemin).convert("L").resize((larg, haut))
    px = img.load()

    out = bytearray()
    out += FF + SO + couleur_texte(BLANC) + couleur_fond(NOIR)
    for ly in range(lignes):
        out += position(ly + 1, 1)
        for cx in range(colonnes):
            bloc = []
            for dy in range(3):
                ligne = []
                for dx in range(2):
                    val = px[cx * 2 + dx, ly * 3 + dy]
                    ligne.append(val >= seuil)   # clair = allume
                bloc.append(ligne)
            out += mosaique_depuis_bloc(bloc)
    out += SI
    return bytes(out)


# =========================================================================
#  CLI
# =========================================================================
def _ecrire_sorties(vdt, base):
    import os
    chemin_vdt = base + ".vdt"
    with open(chemin_vdt, "wb") as f:
        f.write(vdt)
    b64 = base64.b64encode(vdt).decode("ascii")
    print("Ecrit :", chemin_vdt, "(%d octets)" % len(vdt))
    print("Base64 (champ 'content' de la reponse MiniPavi) :")
    print(b64)
    return b64


def main(argv):
    if len(argv) >= 2 and argv[1] == "hello":
        import os
        base = os.path.join(os.path.dirname(__file__), "..", "hello-world", "hello")
        _ecrire_sorties(page_hello(), os.path.normpath(base))
    elif len(argv) >= 3 and argv[1] == "image":
        vdt = image_vers_videotex(argv[2])
        _ecrire_sorties(vdt, "out")
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
