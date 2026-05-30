# 02 — La méthode « tout en XML » (XMLint)

> Source : grammaire **réelle** extraite de `XMLint/demo.xml` et `XMLint/index.php`
> (<https://github.com/ludosevilla/minipaviCli>). Service de démo : code **DEMOXML**
> depuis l'accueil de MiniPavi.

## Idée

**XMLint** est un **interpréteur** : on décrit le service (écrans, navigation,
touches) dans un **fichier XML**, sans écrire de code. C'est la méthode « sans
programmation » que tu cherchais.

Deux briques :

1. **L'interpréteur XMLint** (PHP) — il parle le protocole MiniPavi et lit ton XML.
   👉 **Une instance publique existe** : `http://www.minipavi.fr/XMLint/?xurl=<URL_de_ton_XML>`.
2. **Ton fichier XML** (+ d'éventuels `.vdt` pour les fonds) — la seule chose à écrire.

```
MiniPavi ──POST──▶ XMLint (minipavi.fr) ──cURL GET──▶ ton.xml (sur GitHub Pages)
```

## ✅ Conséquence : héberger « sur GitHub » SANS aucun serveur PHP

- Le **XML et les `.vdt` sont statiques** → **GitHub Pages** convient parfaitement.
- L'interpréteur public de minipavi.fr télécharge ton XML par `xurl=` et l'exécute.
- URL de service à donner à l'émulateur :
  `http://www.minipavi.fr/XMLint/?xurl=https://<user>.github.io/<repo>/minitel/hello-world/hello.xml`

C'est le **vrai chemin MVP « hébergé sur GitHub »** (le `service.json` statique ne
marche pas car MiniPavi appelle en **POST**, que GitHub Pages refuse).

## Grammaire XMLint (réelle)

### Structure générale
```xml
<service>
  <interpreteur url="http://www.minipavi.fr/XMLint/?xurl=" />  <!-- pour appel direct -->
  <debut nom="accueil" />                                       <!-- page de départ -->
  <page nom="accueil"> … </page>
  <page nom="page2"> … </page>
</service>
```

### Une page = `<ecran>` + `<entree>` + `<action>`
```xml
<page nom="accueil">
  <ecran>  … instructions d'affichage … </ecran>
  <entree> … zones de saisie + touches valides … </entree>
  <action defaut="message d'erreur"> … aiguillage … </action>
</page>
```

### Balises de `<ecran>`
| Balise | Rôle |
|---|---|
| `<efface />` | efface l'écran |
| `<position ligne="L" col="C" />` | positionne le curseur |
| `<ecrit texte="…" />` | écrit du texte |
| `<couleur texte="jaune" fond="bleu" />` | couleurs (noir,rouge,vert,jaune,bleu,magenta,cyan,blanc) |
| `<doublehauteur />` `<doublelargeur />` `<taillenormale />` | taille des caractères |
| `<inversion mode="actif|inactif" />` | vidéo inverse |
| `<clignote mode="actif|inactif" />` | clignotement |
| `<souligne mode="actif|inactif" />` | soulignement |
| `<graphique />` … `<texte />` | bascule semi-graphique (G1) puis retour texte (G0) |
| `<repete caractere="X" nombre="40" />` | répète un caractère |
| `<rectangle ligne="" col="" largeur="" hauteur="" couleur="" />` | dessine un cadre |
| `<date />` `<heure />` | insère date/heure |
| `<affiche url="http://…/fond.vdt" />` | charge une page Vidéotex externe (.vdt) |
| `<effacefindeligne />` | efface jusqu'à la fin de ligne |

### Balises de `<entree>`
```xml
<entree>
  <zonesaisie ligne="24" col="15" longueur="1" curseur="visible|invisible" />
  <validation touche="envoi" />        <!-- envoi, suite, retour, sommaire, repetition -->
  <validation touche="repetition" />
</entree>
```

### Balises de `<action>`
```xml
<action defaut="Erreur de saisie!">   <!-- message ligne 0 si choix invalide -->
  <saisie choix="1" touche="envoi" suivant="page1" />
  <saisie choix="2" touche="envoi" suivant="page2" />
  <saisie touche="sommaire" suivant="accueil" />
</action>
```

> Exemple complet et fonctionnel : `../hello-world/hello.xml`.
> Référence à approfondir : `XMLint/XMLint-doc.pdf` (formulaires, cas avancés).

## Alternative plus riche

`iAPX/minipavi-fwk` (PHP 8.1+) offre un support type XMLint avec une architecture plus
structurée : <https://github.com/iAPX/minipavi-fwk>.
