# 01 — Le protocole MiniPavi (service ↔ passerelle)

> Source : code réel de `MiniPaviCli.php` v1.1 (nov. 2023 – déc. 2025),
> Jean-arthur Silve / <contact@minipavi.fr>, licence GPL.
> Dépôt : <https://github.com/ludosevilla/minipaviCli> · doc PDF : `MiniPaviCli-doc.pdf`.

## Principe

MiniPavi est un **client HTTP** vis-à-vis de votre service. À chaque interaction
(connexion, validation d'une saisie par une touche de fonction, appel différé…),
MiniPavi **fait un POST** sur l'URL de votre service avec l'état de la session en
JSON, et **attend une réponse JSON** contenant la page Vidéotex à afficher + la suite
du scénario.

Le service est **sans état imposé** : MiniPavi vous rend à chaque appel le `context`
que vous lui aviez donné, et rappelle l'URL `next` à la prochaine validation.

## Requête : ce que MiniPavi ENVOIE (HTTP POST, corps = JSON)

Lu côté PHP via `file_get_contents("php://input")` puis `json_decode`. Champs (vérifiés) :

```json
{
  "PAVI": {
    "uniqueId":       "...",   // identifiant unique de la connexion
    "remoteAddr":     "...",   // IP, ou "CALLFROM xxxx" (n° tel) si accès RTC/VoIP
    "typesocket":     "...",   // 'websocket' ou 'other'
    "versionminitel": "...",   // version Minitel si connue, sinon '???'
    "content":        [ ],     // tableau : contenu des zones de saisie
    "datas":          "...",   // données diverses facultatives de la passerelle
    "context":        "...",   // le contexte que VOUS aviez renvoyé
    "fctn":           "...",   // touche/évènement (voir ci-dessous)
    "webmedia":       0         // état du lecteur WebMedia (1/0)
  },
  "URLPARAMS": { }              // paramètres éventuels passés dans l'URL du service
}
```

`fctn` peut valoir une **touche de fonction** (`ENVOI`, `SUITE`, `RETOUR`,
`REPETITION`, `GUIDE`, `ANNULATION`, `SOMMAIRE`, `CORRECTION`) ou un **évènement** :
- `CNX` : nouvelle connexion · `FIN` : déconnexion
- `DIRECT` / `DIRECTCNX` : appel direct (voir `directcall`)
- `BGCALL` / `BGCALL-SIMU` / `BGCALL-WM-…` : appels en tâche de fond

## Réponse : ce que votre service RENVOIE (JSON)

Construite par `MiniPaviCli::send(...)`. Champs (vérifiés) :

```json
{
  "version":    "1.1",
  "content":    "<page Vidéotex en BASE64>",
  "context":    "<chaîne libre, ≤ 65000 car., rendue dans PAVI.context au prochain appel>",
  "echo":       "on" | "off",
  "directcall": "no" | "yes" | "yes-cnx",
  "next":       "https://mon-service/etape-suivante",
  "COMMAND":    { "name": "...", "param": { } }   // optionnel
}
```

> **`content` = Vidéotex encodé en base64.** La lib fait exactement :
> `base64_encode(mb_convert_encoding($content,'7bit'))` (passage 7 bits puis base64).
> Notre `tools/videotex.py` produit déjà du 7 bits → un simple `base64_encode` suffit.

- `echo` : si `on`, MiniPavi réaffiche les frappes de l'utilisateur.
- `directcall` : `yes` rappelle `next` immédiatement (fctn=`DIRECT`), `yes-cnx`
  pareil mais à traiter comme une nouvelle connexion (fctn=`DIRECTCNX`). Limité à
  2 appels directs consécutifs.

### `COMMAND` (optionnel) — commandes réelles de la lib

`{ "name": <nom>, "param": { … } }`. Constructeurs fournis :

| Commande (`name`) | Constructeur PHP | Rôle |
|---|---|---|
| `InputTxt`  | `createInputTxtCmd()`  | zone de saisie 1 ligne |
| `InputMsg`  | `createInputMsgCmd()`  | zone de saisie multi-lignes |
| `InputForm` | `createInputFormCmd()` | formulaire multi-champs (+ champs mot de passe) |
| `PushServiceMsg` | `createPushServiceMsgCmd()` | message poussé en ligne 0 à des utilisateurs |
| `BackgroundCall` | `createBackgroundCallCmd()` | appel d'URL différé/programmé |
| `connectToExt` | `createConnectToExtCmd()` | connexion RTC/VoIP |
| `connectToTln` | `createConnectToTlnCmd()` | connexion Telnet |
| `connectToWs`  | `createConnectToWsCmd()`  | connexion WebSocket |
| `duplicateStream` | `createDuplicateStream()` | dupliquer le flux d'un autre utilisateur |
| `setParam` | `createSetParam()` | modifier des paramètres MiniPavi |
| `getScreen` / `getScreenList` | `createGetScreen()` / `…List()` | captures d'écran |
| `libCnx` | `createLibCnxCmd()` | demander la déconnexion |

Zones de saisie : `createInputTxtCmd($posX,$posY,$length,$validWith,$cursor,$spaceChar,$char,$preFill)`.
`validWith` est un masque (`MSK_ENVOI=128`, `MSK_SUITE=64`, `MSK_RETOUR=4`,
`MSK_REPETITION=8`, `MSK_SOMMAIRE=1`, `MSK_GUIDE=16`, `MSK_CORRECTION=32`,
`MSK_ANNULATION=2`, `MSK_AUTOSEND=256`).

## Codes Vidéotex (constantes de la lib, utiles partout)

| Constante | Octet(s) | Effet |
|---|---|---|
| `VDT_CLR` | `0x0C` | efface l'écran |
| `VDT_G0` / `VDT_G1` / `VDT_G2` | `0x0F` / `0x0E` / `0x19` | jeu texte / semi-graphique / accents |
| `VDT_POS` | `0x1F` + `chr(64+ligne)` + `chr(64+col)` | positionne le curseur |
| `VDT_REP` | `0x12` + `chr(63+n)` | répète le dernier caractère n fois |
| `VDT_CLRLN` | `0x18` | efface jusqu'à la fin de ligne |
| `VDT_SZDBLH/W/HW` | `0x1B` + `0x4D/4E/4F` | double hauteur / largeur / taille |
| `VDT_TXT*` (couleur texte) | `0x1B` + `0x40..0x47` | noir,rouge,vert,jaune,bleu,magenta,cyan,blanc |
| `VDT_BG*` (couleur fond) | `0x1B` + `0x50..0x57` | idem pour le fond |
| `VDT_BLINK` / `VDT_FIXED` | `0x1B` + `0x48` / `0x49` | clignotement on/off |
| `VDT_FDINV` / `VDT_FDNORM` | `0x1B` + `0x5D` / `0x5C` | fond inversé / normal |
| `VDT_START/STOPUNDERLINE` | `0x1B` + `0x5A` / `0x59` | soulignement (et disjoint en mosaïque) |

> ⚠️ `setPos($col,$line)` côté lib prend **(colonne, ligne)** en arguments mais émet
> l'octet **ligne d'abord** : `0x1F, 0x40+ligne, 0x40+colonne`. Notre `videotex.py`
> expose `position(ligne, colonne)` (même ordre d'octets).

> 💡 Couleur de **fond** = attribut « série » : il faut souvent un **espace** pour la
> « valider » (cf. `XMLint/demo.xml` : *« L'espace est nécessaire pour valider la
> couleur de fond »*).

## Squelette minimal d'un service PHP

```php
<?php
require 'MiniPaviCli.php';
use MiniPavi\MiniPaviCli;

MiniPaviCli::start();                 // 1) lit la requête (php://input)

$vdt  = VDT_CLR;                      // 2) construit la page Vidéotex
$vdt .= MiniPaviCli::setPos(13, 6);   //    (colonne 13, ligne 6)
$vdt .= VDT_TXTYELLOW . VDT_SZDBLHW . "HELLO WORLD";

MiniPaviCli::send(                    // 3) répond (content base64 fait par la lib)
    $vdt,
    'https://mon-service/',           // next
    '',                               // context
    false                             // echo
);
```

> Voir `../hello-world/index.php` pour une version **sans la lib** (JSON écrit à la
> main) — pédagogique et facile à porter dans un autre langage.

## Tester un service

- **Émulateur web** : `http://www.minipavi.fr/emulminitel/?url=<URL_DE_VOTRE_SERVICE>`
  (ex. confirmé dans les exemples :
  `http://www.minipavi.fr/emulminitel/index.php?url=http://www.monsite.com/monscript.php`).
- **WebSocket** : `wss://go.minipavi.fr:8181/?url=<URL_DE_VOTRE_SERVICE>` (ou
  `ws://go.minipavi.fr:8182/?url=…`).
- **Vrai Minitel 1B** : via le **Minimit** (pont WiFi↔WebSocket), ou par téléphone
  au **09 72 10 17 21**.

> Astuce vue dans la lib : si on ouvre l'URL d'un service PHP directement depuis un
> navigateur (User-Agent ≠ `MiniPAVI`), `start()` **redirige automatiquement** vers
> l'émulateur — pratique pour tester d'un simple clic.
