# 00 — Inventaire des ressources Minitel / MiniPavi / Vidéotex

> Collecte de la phase 1. Recherche effectuée le 2026-05-30.
> Statut des liens : non revérifiés un par un, à confirmer à l'usage.

## La passerelle MiniPavi (le cœur du système)

- **Site officiel** : <https://www.minipavi.fr/> — « MiniPavi, Minitel is still alive! »
- **Émulateur Minitel web** : <https://www.minipavi.fr/emulminitel/> (pratique pour tester un service)
- **Accès WebSocket** : `ws://go.minipavi.fr:8182` (clair) / `wss://go.minipavi.fr:8181` (TLS)
- **Code de la passerelle** : <https://github.com/ludosevilla/minipavi> — *Passerelle MINI Point d'Accès VIdeotex*.
  Accepte les connexions **websocket (ssl ou non), telnet, et modem V23**.
- MiniPavi est 100 % logiciel, écrit en **PHP** (+ Asterisk + softmodem pour l'accès téléphonique).

## Développer un service

- **MiniPaviCli (lib PHP + exemples)** : <https://github.com/ludosevilla/minipaviCli>
  - Classe `MiniPaviCli.php` (dialogue avec la passerelle).
  - Helpers : `DisplayPaginatedText.php`, `DisplayList.php`.
  - **Doc** : `MiniPaviCli-doc.pdf` (protocole service↔MiniPavi).
  - **Exemples de services** : MiniChat, France24, MiniSncf, **XMLint**, MiniMeteo.
  - Aussi sur Packagist : <https://packagist.org/packages/ludosevilla/minipavi-cli>
- **XMLint** (sous-dossier de minipaviCli) : interpréteur **XML** pour créer un service
  **sans programmer**. Fichiers : `index.php`, `XMLfunctions.php`, `demo.xml`,
  `*.vdt`, `XMLint-doc.pdf`.
  - **Instance publique** : `http://www.minipavi.fr/XMLint/?xurl=<URL_de_ton_XML>`
    → permet d'héberger juste un XML statique (GitHub Pages) et de le faire exécuter.
  - Démo en ligne : code d'accès **DEMOXML** depuis l'accueil de MiniPavi.
- **minipavi-fwk (framework PHP)** : <https://github.com/iAPX/minipavi-fwk> — PHP 8.1+,
  sépare présentation / touches / interaction, support des applis « XMLint ».
- **SDK Kotlin** : <https://github.com/outadoc/minipavi-kotlin> (Ktor).
- **Adaptateur JS** : <https://github.com/immjs/minitel-minipavi> + lib UI `immjs/minitel`.

## Éditeurs de pages / images Vidéotex

- **MiEdit** (éditeur de pages Minitel en ligne) : <https://www.minipavi.fr/miedit/>
  → permet de **dessiner** une page/image Vidéotex et d'exporter le `.vdt`. C'est
  l'alternative en ligne au logiciel Windows.
- **MiniPavi WebMedia** : envoi simultané de média (vidéo/son/image côté navigateur)
  pour enrichir l'expérience : <https://www.minipavi.fr/webmedia/>

## Spécifications Vidéotex / Minitel (pour le convertisseur d'images)

- **STUM1B** — *Spécifications Techniques d'Utilisation du Minitel 1B* (la bible) :
  <https://jbellue.github.io/stum1b/>
- **Format VDT/Vidéotex expliqué (Anto80)** : <https://anto80.com/en-us/format-minitel-videotex>
- **Doc technique Minitel (Zigazou)** : <https://zigazou.dev/minitel>
- **Wikipédia Vidéotex** : <https://fr.wikipedia.org/wiki/Vid%C3%A9otex>
- **Antiope (le standard FR)** : <https://fr.wikipedia.org/wiki/Antiope_(t%C3%A9l%C3%A9texte)>
- **Norme CCITT T.100** (présentation Vidéotex).
- **« Comment ça marche — Minitel »** : <https://hxxp.fr/minitel/>
- **Rapport technique (yip.free.fr)** : <http://yip.free.fr/bidouilles/minitel/minitel.doc.html>

## Bibliothèques / outils de conversion d'image

- **PyMinitel (Python, Zigazou)** : <https://github.com/Zigazou/PyMinitel> — pilote un
  Minitel sous Linux ; contient la logique d'encodage **semi-graphique** et une classe
  **`ImageMinitel`** (conversion d'image → Vidéotex). **Référence n°1 pour le convertisseur.**
- **Retel (TypeScript, Zigazou)** : <https://github.com/Zigazou/Retel> — lib Vidéotex pour navigateur.
- **Minitel4th (FORTH, Zigazou)** : <https://github.com/Zigazou/Minitel4th>
- **Photo → Minitel (Hackaday)** : <https://hackaday.io/project/164360-photo-to-minitel>
- **minitelle (PyPI)** : <https://pypi.org/project/minitelle/>
- **EMinEx** (émulateur terminal Vidéotex pour MSX) : <https://github.com/ludosevilla/EMinEx/>

## Listes & communautés

- **awesome-minitel** : <https://github.com/bill-of-materials/awesome-minitel>
- **Musée du Minitel (forum)** : <https://forum.museeminitel.fr/> (fil MiniPavi : `/t/passerelle-minipavi/1294`)
- **Labomedia — le Minitel** : <https://ressources.labomedia.org/minitel>
- **GitHub topic `minitel`** : <https://github.com/topics/minitel>

## Matériel (contexte perso)

- **Minimit** (redonne vie aux Minitel, fait le pont WiFi/websocket) :
  <https://github.com/multiplie-fr/minimit>
