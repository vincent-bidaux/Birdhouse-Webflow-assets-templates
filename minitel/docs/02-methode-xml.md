# 02 — La méthode « tout en XML » (XMLint)

> Source : service **XMLint** dans <https://github.com/ludosevilla/minipaviCli>
> (`XMLint/` : `index.php`, `XMLfunctions.php`, `demo.xml`, `*.vdt`, `XMLint-doc.pdf`).

## Idée

**XMLint** est un **interpréteur XML** : au lieu d'écrire du PHP, on décrit le service
(les écrans, la navigation, les touches) dans un **fichier XML**. C'est la méthode
« sans programmation » que tu avais repérée.

Deux briques :

1. **L'interpréteur** `XMLint` (du PHP, fourni dans `minipaviCli`) — c'est lui qui
   parle le protocole MiniPavi et lit votre XML.
2. **Votre fichier XML** (+ d'éventuels `.vdt` pour les fonds d'écran) — c'est la seule
   chose que vous écrivez.

```
MiniPavi ──HTTP──▶ XMLint (index.php) ──lit──▶ votre.xml (+ fonds .vdt)
```

## Conséquence pour l'hébergement « GitHub »

- Le **XML et les `.vdt` sont des fichiers statiques** → hébergeables sur **GitHub Pages**.
- Il faut **un endroit qui exécute XMLint** (du PHP). Deux cas :
  - utiliser une **instance XMLint déjà en ligne** (à confirmer : si minipavi.fr en
    héberge une publique, on lui passe l'URL de notre XML) ;
  - ou héberger soi-même `XMLint/` sur un petit hébergeur PHP gratuit, configuré pour
    lire notre XML sur GitHub Pages.

> Pour un MVP **100 % statique sur GitHub** sans aucun PHP, voir aussi l'approche
> « `service.json` statique » dans `../hello-world/README.md`.

## Esquisse de structure XML (à valider sur `demo.xml` / `XMLint-doc.pdf`)

Le format réel n'a pas pu être extrait octet par octet (le terminal d'ingestion
bloquait sur les `.vdt` contenant des codes de contrôle). Structure attendue, à
recaler sur `demo.xml` :

```xml
<?xml version="1.0" encoding="utf-8"?>
<service>
  <page name="accueil">
    <!-- fond d'écran Vidéotex optionnel -->
    <background src="fond.vdt"/>
    <!-- texte / contenu Vidéotex -->
    <text x="10" y="12">HELLO WORLD</text>
    <!-- navigation par touche -->
    <key name="ENVOI" goto="suite"/>
    <key name="SOMMAIRE" goto="accueil"/>
  </page>
  <page name="suite">
    <text x="2" y="2">Page suivante…</text>
    <key name="RETOUR" goto="accueil"/>
  </page>
</service>
```

> ⚠️ **À faire** : récupérer `XMLint/demo.xml` et `XMLint/XMLint-doc.pdf` du dépôt
> `ludosevilla/minipaviCli` pour figer la grammaire exacte (noms de balises, attributs,
> zones de saisie, inclusion de `.vdt`). Une fois validée, mettre à jour
> `../hello-world/hello.xml`.

## Voir aussi

- `iAPX/minipavi-fwk` propose aussi un support des applications type XMLint avec une
  structure plus riche : <https://github.com/iAPX/minipavi-fwk>.
