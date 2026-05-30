# MVP — « HELLO WORLD » sur Minitel

Une page Vidéotex affichant **HELLO / WORLD**, prête à être servie à un Minitel via
**MiniPavi** (émulateur web ou vrai Minitel 1B + Minimit).

## Contenu du dossier

| Fichier | Rôle |
|---|---|
| `hello.vdt` | La **page Vidéotex** (octets bruts). Générée par `../tools/videotex.py`. |
| `service.json` | Réponse **MiniPavi** prête à l'emploi (Vidéotex en **base64**). Hébergement **statique**. |
| `index.php` | Le **même service en PHP** (méthode officielle, tout hébergeur PHP). |
| `hello.xml` | Version **XMLint** (sans code). *Grammaire à valider, cf docs/02.* |

Régénérer la page après modification du script :

```bash
cd ../tools && python3 videotex.py hello
# régénère hello.vdt, puis recrée service.json :
cd ../hello-world && python3 -c "import base64,json;v=open('hello.vdt','rb').read();json.dump({'version':'1.0','content':base64.b64encode(v).decode(),'context':'','echo':'off','next':'','directcall':'no'},open('service.json','w'),indent=2)"
```

## Comment héberger « sur GitHub » et tester

Le Minitel ne parle pas HTTP : c'est **MiniPavi** qui appelle votre URL puis traduit
le Vidéotex vers le Minitel. Trois options, de la plus simple à la plus complète :

### Option A — `service.json` statique sur **GitHub Pages** (le plus simple)

1. Activer **GitHub Pages** sur ce dépôt (Settings → Pages → branche + dossier).
2. L'URL publique du fichier sera par ex. :
   `https://<user>.github.io/<repo>/minitel/hello-world/service.json`
3. Donner cette URL à MiniPavi via l'émulateur (paramètre `url=`), ex. :
   `https://www.minipavi.fr/emulminitel/` puis l'URL du service.

> ⚠️ **À vérifier** : GitHub Pages ne sert que des fichiers **statiques en GET** (pas
> de POST). Ça suffit pour une **page unique** non interactive comme ce Hello World si
> MiniPavi accepte une réponse statique. Dès qu'on veut de l'**interaction** (saisies,
> navigation), il faut un service **dynamique** → Option B ou C.

### Option B — `index.php` sur un hébergeur **PHP** (recommandé, marche à coup sûr)

1. Déposer `index.php` **et** `hello.vdt` sur un hébergeur PHP (même gratuit).
2. URL du service : `https://mon-hebergeur/.../index.php`.
3. Tester dans l'émulateur MiniPavi avec cette URL.
4. C'est la méthode des exemples officiels (`ludosevilla/minipaviCli`) → la plus sûre,
   et la base pour rendre le service **interactif** ensuite.

### Option C — `hello.xml` via **XMLint** (sans programmer)

Héberger `hello.xml` en statique (GitHub Pages OK) et le faire lire par une instance
**XMLint**. Voir `../docs/02-methode-xml.md` (grammaire à figer d'abord).

## Tester sur le **vrai Minitel 1B**

Via le **Minimit** : configurer la connexion vers MiniPavi / l'URL du service, puis
ouvrir le service. (Le Minimit fait le pont WiFi ↔ websocket vers MiniPavi.)

## Aperçu (rendu ASCII approximatif)

```
+----------------------------------------+
|                                        |
|          ####################          |   <- bande mosaïque (bleu)
|                                        |
|                                        |
|                                        |
|            HELLO                        |   <- jaune, double taille
|                                        |
|                                        |
|            WORLD                        |   <- cyan, double taille
|                                        |
|                                        |
|                                        |
|        Mon premier site Minitel        |   <- blanc clignotant
|                                        |
|      via MiniPavi - 40x24 caracteres   |   <- vert
|                                        |
...
|          ####################          |   <- bande mosaïque (magenta)
...
|   Tapez ENVOI pour recommencer         |   <- blanc
+----------------------------------------+
```
