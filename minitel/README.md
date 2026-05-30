# Minitel — Faire des sites Minitel (MiniPavi / Minimit)

Projet personnel : développer des **services Minitel** (« sites Minitel ») et un
**convertisseur d'images au format Vidéotex**, consultables sur un vrai Minitel 1B
(via un boîtier **Minimit**) ou dans un émulateur, le tout passant par la passerelle
**MiniPavi**.

Ce dossier est le **fruit de la phase 1 : recherche, collecte et ingestion des
ressources** de l'écosystème, plus un **MVP « HELLO WORLD »** prêt à héberger.

---

## TL;DR — comment ça marche

```
┌──────────┐    websocket / telnet / modem V23     ┌───────────┐   HTTP    ┌──────────────┐
│ Minitel  │  ◀───────────────────────────────────▶│  MiniPavi │ ◀───────▶ │ VOTRE SERVICE │
│ 1B +     │       (l'utilisateur tape/valide)      │ passerelle│  (JSON +  │ (PHP, XML,    │
│ Minimit  │                                        │  publique │ vidéotex) │  ou statique) │
└──────────┘                                        └───────────┘           └──────────────┘
```

1. L'utilisateur (vrai Minitel via Minimit, ou émulateur web) se connecte à **MiniPavi**.
2. MiniPavi appelle **votre programme** par une requête **HTTP** et lui envoie l'état
   de la session (touches tapées, contexte…) en **JSON**.
3. Votre programme répond en **JSON** avec une **page Vidéotex** (encodée en base64).
4. MiniPavi traduit et envoie les octets Vidéotex au Minitel.

Donc, concrètement, **« faire un site Minitel » = héberger un programme/fichier**
accessible par une URL, puis **donner cette URL à MiniPavi** (dans l'émulateur ou en
déclarant le service).

---

## Les 2 (en fait 3) façons de programmer un service

| Méthode | Pour qui | Hébergement | Voir |
|---|---|---|---|
| **PHP + `MiniPaviCli`** | Services dynamiques, interactifs | Hébergement **PHP** | [`docs/01-minipavi-protocole.md`](docs/01-minipavi-protocole.md) |
| **XML (`XMLint`)** | Services simples, **sans programmer** | Fichiers **statiques** (GitHub Pages OK) | [`docs/02-methode-xml.md`](docs/02-methode-xml.md) |
| **N'importe quel langage** | Le protocole est documenté | Au choix | [`docs/01-minipavi-protocole.md`](docs/01-minipavi-protocole.md) |

> Le « PHP » que tu avais repéré = la lib **MiniPaviCli**. Le « tout en XML » = **XMLint**.

---

## Le format des images : Vidéotex (semi-graphique)

Le Minitel n'affiche pas des PNG/JPG : il affiche une grille **40 × 25** de
caractères. Les « images » utilisent le **mode semi-graphique mosaïque** : chaque
case est découpée en **2 × 3 = 6 pseudo-pixels** (donc une « image » fait au mieux
**80 × 72 pseudo-pixels**), avec 8 couleurs.

Écrire un **convertisseur d'image → Vidéotex** est donc tout à fait faisable (pas
besoin du logiciel Windows). Toute la spec utile est dans
[`docs/03-videotex-spec.md`](docs/03-videotex-spec.md), et un **prototype Python sans
dépendance** est dans [`tools/`](tools/).

---

## Le MVP : « HELLO WORLD »

Voir [`hello-world/`](hello-world/) :

- `hello.vdt` — la page Vidéotex brute (octets) générée par le script.
- `service.json` — la réponse MiniPavi (vidéotex en base64) pour un hébergement statique.
- `index.php` — le même service en PHP (méthode officielle, marche sur tout hébergeur PHP).
- `hello.xml` — la version **XMLint** (zéro code).
- généré par [`tools/videotex.py`](tools/videotex.py).

Guide pas-à-pas d'hébergement et de test : [`hello-world/README.md`](hello-world/README.md).

---

## Index des ressources collectées

Tout l'inventaire (liens, dépôts, émulateurs, éditeurs, libs, docs) est dans
[`docs/00-ressources.md`](docs/00-ressources.md).

## Statut / prochaines étapes

- [x] Phase 1 : recherche + ingestion des ressources de l'écosystème.
- [x] MVP Hello World (vidéotex + PHP + JSON statique + XML).
- [x] Prototype d'encodeur Vidéotex (texte + base de la conversion d'image).
- [ ] À faire : convertisseur d'image complet (tramage, mosaïque couleur).
- [ ] À faire : déployer et tester sur le vrai Minitel via Minimit.
