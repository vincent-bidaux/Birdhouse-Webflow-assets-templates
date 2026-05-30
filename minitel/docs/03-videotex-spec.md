# 03 — Spécifications Vidéotex (pour écrire un convertisseur d'image)

> Synthèse pour implémenter un encodeur Vidéotex (texte + images semi-graphiques).
> Références à valider/approfondir : **STUM1B** <https://jbellue.github.io/stum1b/>,
> Anto80 <https://anto80.com/en-us/format-minitel-videotex>, Zigazou
> <https://zigazou.dev/minitel> et le code **`PyMinitel`** (classe `ImageMinitel`).

Le Minitel suit le profil **Télétel / Vidéotex** (norme proche CEPT profil 2,
CCITT T.100, standard FR *Antiope*).

## 1. L'écran

- Grille **40 colonnes × 24 lignes** utiles + **1 ligne de service** (ligne 0, en haut).
  → souvent décrit comme « 40 × 25 ».
- Chaque case fait **8 × 10 pixels**.
- **8 couleurs** (sur Minitel monochrome = 8 niveaux de gris).
- Positions : ligne **1–24**, colonne **1–40** (la ligne 0 est spéciale).

## 2. Deux jeux de caractères

| Jeu | Contenu | Activation |
|---|---|---|
| **G0** | alphanumérique (≈ ASCII) | `SI` = `0x0F` (état par défaut) |
| **G1** | semi-graphique **mosaïque** | `SO` = `0x0E` |

On bascule en mode image avec `SO` (0x0E) et on revient au texte avec `SI` (0x0F).

## 3. Le mode semi-graphique (mosaïque) — le cœur de la conversion d'image

Chaque case est divisée en **2 colonnes × 3 lignes = 6 pseudo-pixels** :

```
 p1 | p2
----+----
 p3 | p4
----+----
 p5 | p6
```

Une page entière fait donc au mieux **80 × 72 pseudo-pixels** (40·2 × 24·3).

### Encodage d'un caractère mosaïque (6 bits → 1 octet)

On associe un bit à chaque pseudo-pixel allumé :

| pixel | poids |
|---|---|
| p1 (haut-gauche)  | 1   (bit 0) |
| p2 (haut-droite)  | 2   (bit 1) |
| p3 (milieu-gauche)| 4   (bit 2) |
| p4 (milieu-droite)| 8   (bit 3) |
| p5 (bas-gauche)   | 16  (bit 4) |
| p6 (bas-droite)   | 32  (bit 5) |

Soit `b` (0–63) la somme des poids des pixels allumés. L'octet à émettre est :

```
si  b < 32 :  octet = 0x20 + b                  → plage 0x20..0x3F
sinon      :  octet = 0x40 + b                  → plage 0x60..0x7F
```

Formulation compacte : `octet = 0x20 | (b & 0x1F) | ((b & 0x20) << 1)`.

(La plage 0x40–0x5F en G1 n'est pas mosaïque ; on l'évite. Les 64 motifs
mosaïque vivent dans 0x20–0x3F et 0x60–0x7F.)

> ⚠️ Limite « 1 couleur par case » : dans une même case, on ne peut avoir
> **qu'une couleur d'avant-plan + une couleur de fond**. Les 6 pseudo-pixels
> « allumés » prennent la couleur d'avant-plan, les autres la couleur de fond.
> Un bon convertisseur choisit, par case, le meilleur couple (fg, bg) + motif.

### Disjoint / contigu

En mosaïque, `ESC 0x5A` (= lignage/disjoint) et `ESC 0x59` séparent ou accolent les
pseudo-pixels (petits espaces entre eux) → effet visuel « grille ».

## 4. Couleurs

Ordre standard Télétel (index 0–7) :

| idx | couleur | gris (monochrome) |
|---|---|---|
| 0 | noir     | le plus sombre |
| 1 | rouge    | |
| 2 | vert     | |
| 3 | jaune    | |
| 4 | bleu     | |
| 5 | magenta  | |
| 6 | cyan     | |
| 7 | blanc    | le plus clair |

Luminance croissante (utile pour le tramage N&B) :
`noir(0) < bleu(4) < rouge(1) < magenta(5) < vert(2) < cyan(6) < jaune(3) < blanc(7)`.

- **Couleur d'avant-plan (texte/forme)** : `ESC` (0x1B) + `0x40 + idx`.
- **Couleur de fond** : `ESC` (0x1B) + `0x50 + idx`.

> Sémantique « série/parallèle » : la couleur de fond est un *attribut de zone* qui
> prend effet à partir de la position suivante. Détails exacts → STUM1B.

## 5. Autres attributs (préfixe `ESC` = 0x1B)

| Effet | Code |
|---|---|
| Clignotement | `ESC 0x48` |
| Fixe (arrêt clignotement) | `ESC 0x49` |
| Taille normale | `ESC 0x4C` |
| Double hauteur | `ESC 0x4D` |
| Double largeur | `ESC 0x4E` |
| Double taille | `ESC 0x4F` |
| Masquage | `ESC 0x58` |
| Fin de masquage | `ESC 0x5F` |
| Début lignage / disjoint | `ESC 0x5A` |
| Fin lignage / contigu | `ESC 0x59` |
| Inversion fond/forme | `ESC 0x5D` |
| Fond normal | `ESC 0x5C` |

## 6. Codes de contrôle & déplacements du curseur

| Octet | Nom | Effet |
|---|---|---|
| `0x0C` | FF | efface l'écran + curseur en haut à gauche |
| `0x1E` | RS | curseur en haut à gauche (home) |
| `0x0D` | CR | début de ligne |
| `0x0A` | LF | ligne suivante |
| `0x0B` | VT | ligne précédente |
| `0x08` | BS | colonne précédente |
| `0x09` | HT | colonne suivante |
| `0x18` | CAN | efface de la position jusqu'à la fin de ligne |
| `0x0E` | SO | passage semi-graphique (G1) |
| `0x0F` | SI | passage alphanumérique (G0) |

### Positionnement direct du curseur

```
US (0x1F)  +  (0x40 + ligne)  +  (0x40 + colonne)
```
avec `ligne` 1–24 et `colonne` 1–40.

### Répétition d'un caractère

```
REP (0x12)  +  (0x40 + n)     → répète le DERNIER caractère n fois
```

### Caractères accentués (en G0)

```
SS2 (0x19)  +  <code diacritique>  +  <lettre>
```
Ex. `é` = `0x19 0x42 'e'` ; `è` = `0x19 0x41 'e'` ; cédille `ç` = `0x19 0x4B 'c'`.

## 7. Algorithme de conversion image → Vidéotex (semi-graphique)

1. **Redimensionner** l'image en **80 × 72** (ou 80 × (3·N) pour N lignes).
2. Pour chaque **case** = bloc **2 × 3** de pseudo-pixels :
   a. Choisir une **couleur de fond** et une **couleur d'avant-plan** (ex. par
      k-means à 2 couleurs sur le bloc, ou seuil N&B → noir/blanc).
   b. Classer chacun des 6 pixels en « avant-plan » ou « fond » (tramage/seuil).
   c. Construire l'octet mosaïque (cf. §3).
3. **Émettre** le flux : `SO` + pour chaque ligne, positionnement + `ESC` couleurs
   + octets mosaïque ; `SI` à la fin.
4. (Optionnel) **tramage** (Floyd–Steinberg) avant binarisation pour un meilleur rendu.

Le prototype `../tools/videotex.py` implémente l'encodage texte + une première
version de l'encodage image (seuil N&B). À enrichir avec couleur + tramage en
s'inspirant de la classe **`ImageMinitel`** de PyMinitel.

## 8. Points à figer ensuite (TODO précision)

- Récupérer STUM1B (chapitres attributs série/parallèle) pour la sémantique exacte
  des attributs de fond et du lignage.
- Comparer l'octet mosaïque avec `PyMinitel/minitel/ImageMinitel.py` (ordre des bits).
- Vérifier la ligne de service (ligne 0) et le comportement `US 0x40 0x41`.
