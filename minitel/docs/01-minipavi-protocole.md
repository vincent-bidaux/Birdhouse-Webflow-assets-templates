# 01 — Le protocole MiniPavi (service ↔ passerelle)

> Source : commentaire d'en-tête de `MiniPaviCli.php`
> (<https://github.com/ludosevilla/minipaviCli>, auteur Jean-arthur Silve, licence GNU AGPL).
> La doc complète est dans `MiniPaviCli-doc.pdf` du même dépôt.

## Principe

MiniPavi est un **client HTTP** vis-à-vis de votre service. À chaque interaction de
l'utilisateur (connexion, validation d'une saisie avec une touche de fonction…),
MiniPavi **appelle l'URL de votre service** en lui passant l'état de la session en
JSON, et **attend une réponse JSON** contenant la page Vidéotex à afficher et la suite
du scénario.

Votre service est donc **sans état imposé** : MiniPavi vous renvoie à chaque appel le
`context` que vous lui aviez donné, et l'URL `next` à rappeler.

## Requête : ce que MiniPavi ENVOIE à votre service

JSON (vérifié depuis la source) :

```json
{
  "version": "...",
  "params": { },                  // paramètres passés via 'urlparams' lors de l'appel (optionnel)
  "PAVI": {
    "version": "...",
    "uniqueId": "...",            // identifiant unique utilisateur (> 0)
    "remoteAddr": "...",          // adresse IP de l'utilisateur
    "typesocket": "...",          // websocketssl | websocket | telnet | telnetssl | other
    "versionMinitel": "...",      // version du Minitel (0x7B lors d'une vraie connexion Minitel)
    "content": [ ],               // tableau : contenu des zones de saisie (cf AddInputZone)
    "context": "...",             // contexte que VOUS aviez renvoyé (cf SetContext) — optionnel
    "fctn": "..."                 // touche de fonction ayant validé : ENVOI, SUITE, RETOUR, etc.
  }
}
```

Touches de fonction (`fctn`) du Minitel : `ENVOI`, `SUITE`, `RETOUR`, `REPETITION`,
`GUIDE`, `ANNULATION`, `SOMMAIRE`, `CORRECTION`, `CONNEXIONFIN`.

## Réponse : ce que votre service RENVOIE à MiniPavi

Réponse JSON. Champs principaux (d'après la lib `MiniPaviCli` ; à recouper avec
`MiniPaviCli-doc.pdf`) :

```json
{
  "version": "1.0",
  "content": "<page Vidéotex encodée en BASE64>",
  "context": "<chaîne libre, vous sera rendue dans PAVI.context au prochain appel>",
  "echo":    "off",                 // "on"/"off" : MiniPavi ré-affiche-t-il les frappes
  "next":    "https://mon-service/next",  // URL appelée à la prochaine validation
  "directcall": "no",               // "yes" => rappeler 'next' immédiatement sans attendre de saisie
  "COMMAND": { }                    // optionnel : commandes spéciales (voir ci-dessous)
}
```

> **Important : `content` est du Vidéotex (octets bruts) encodé en base64.**
> En PHP : `base64_encode($videotex)`. MiniPavi décode et envoie les octets au Minitel.

### Le sous-objet `COMMAND` (optionnel)

Sert à piloter MiniPavi au-delà du simple affichage. Variantes typiques (selon la
version de la lib — à confirmer dans le PDF) :

- **zones de saisie** : définir des champs où l'utilisateur tape (position, longueur),
  généralement construites côté lib via `AddInputZone(...)` / `InputTxt` / `InputMsg`.
- **`BackgroundCall`** : faire appeler une URL en tâche de fond.
- **`PushServiceMsg`** : pousser un message à l'utilisateur.
- **connexion / déconnexion** : raccrocher, rediriger vers un autre service.
- **WebMedia** : envoyer un média au navigateur (mode émulateur enrichi).

## Côté PHP : squelette minimal avec `MiniPaviCli`

```php
<?php
require_once 'MiniPaviCli.php';

// 1) Lire la requête entrante de MiniPavi
$pavi = MiniPaviCli::getVar();   // renvoie l'objet PAVI décodé

// 2) Construire la page Vidéotex (octets bruts)
$vdt  = "\x0c";                   // FF = efface l'écran
$vdt .= "HELLO WORLD";

// 3) Répondre à MiniPavi (content sera base64-encodé par la lib)
MiniPaviCli::Out(
    $vdt,                         // contenu Vidéotex
    'https://mon-service/',       // next
    '',                           // context
    [],                          // commandes / zones de saisie
    false                         // directcall
);
```

> Les noms exacts des méthodes (`getVar`, `Out`, `AddInputZone`, `SetContext`, …)
> et la signature précise sont à vérifier dans `MiniPaviCli.php`. Le squelette
> ci-dessus illustre le flux ; voir `../hello-world/index.php` pour une version qui
> n'utilise pas la lib et écrit le JSON « à la main » (utile pour comprendre, et pour
> ré-implémenter dans un autre langage).

## Tester un service

1. Héberger le service à une URL **publique** (PHP, ou JSON/XML statique).
2. Ouvrir l'émulateur : <https://www.minipavi.fr/emulminitel/>, ou se connecter en
   websocket en passant l'URL du service. Format historiquement utilisé :
   `ws://go.minipavi.fr:8182/?url=https://mon-service/`.
3. Sur un **vrai Minitel** : via le **Minimit**, pointer la connexion vers MiniPavi /
   l'URL du service.

> Le mécanisme exact de déclaration (paramètre `url=` de l'émulateur vs. enregistrement
> d'un service auprès de MiniPavi) est à confirmer dans la doc — c'est le seul point
> non vérifié à 100 % de cette page.
