# MVP — « HELLO WORLD » sur Minitel

Une page Vidéotex affichant **HELLO / WORLD**, prête à être servie à un Minitel via
**MiniPavi** (émulateur web ou vrai Minitel 1B + Minimit).

## Contenu du dossier

| Fichier | Rôle | Hébergement |
|---|---|---|
| `hello.xml` | Version **XMLint** (sans code) — **recommandé pour héberger sur GitHub** | statique (GitHub Pages) |
| `index.php` | Le **même service en PHP** (protocole MiniPavi écrit à la main) | hébergeur **PHP** |
| `hello.vdt` | La **page Vidéotex brute** (octets), générée par `../tools/videotex.py` | — |
| `service.json` | **Exemple de référence** de la réponse MiniPavi (Vidéotex en base64) | (cf. note ⚠️) |

Régénérer la page après modification du script :

```bash
cd ../tools && python3 videotex.py hello        # régénère hello.vdt + affiche le base64
# puis recréer service.json (exemple de réponse) :
cd ../hello-world && python3 -c "import base64,json;v=open('hello.vdt','rb').read();json.dump({'version':'1.1','content':base64.b64encode(v).decode(),'context':'','echo':'off','next':'','directcall':'no'},open('service.json','w'),indent=2)"
```

## Comment ça marche (rappel)

Le Minitel ne parle pas HTTP : c'est **MiniPavi** qui **POST** sur l'URL de votre
service, reçoit du **JSON** (Vidéotex en base64), puis l'envoie au Minitel.

> ⚠️ Comme l'appel est un **POST**, un simple fichier **statique** (`service.json`)
> sur GitHub Pages **ne fonctionne pas** comme endpoint (GitHub Pages refuse le POST).
> `service.json` est fourni uniquement comme **exemple du format de réponse**.
> Pour héberger « sur GitHub » sans serveur, utilisez la **voie XML** (Option A).

## Héberger et tester

### Option A — `hello.xml` via l'interpréteur public XMLint (recommandé, 100 % GitHub)

1. Activer **GitHub Pages** (Settings → Pages → branche `claude/minitel-site-dev-exLum`
   ou `master`, dossier racine).
2. URL publique du XML, par ex. :
   `https://<user>.github.io/<repo>/minitel/hello-world/hello.xml`
3. URL du **service** = interpréteur public + ton XML :
   `http://www.minipavi.fr/XMLint/?xurl=https://<user>.github.io/<repo>/minitel/hello-world/hello.xml`
4. Tester dans l'émulateur :
   `http://www.minipavi.fr/emulminitel/?url=` suivi (URL-encodé) de l'URL du service
   ci-dessus.

> Voie « que du XML » + hébergement statique GitHub = exactement le besoin initial.

### Option B — `index.php` sur un hébergeur **PHP** (le plus flexible)

1. Déposer `index.php` **et** `hello.vdt` sur un hébergeur PHP (même gratuit).
2. URL du service : `https://mon-hebergeur/.../index.php`.
3. Tester : `http://www.minipavi.fr/emulminitel/?url=https://mon-hebergeur/.../index.php`
   (ouvrir l'URL du service directement dans un navigateur redirige aussi vers
   l'émulateur, voir docs/01).
4. Base recommandée pour rendre le service **interactif** ensuite (saisies, pages,
   via la lib `MiniPaviCli` et ses commandes `InputTxt`/`InputForm`…).

## Tester sur le **vrai Minitel 1B**

Via le **Minimit** (pont WiFi ↔ WebSocket) : pointer vers
`wss://go.minipavi.fr:8181/?url=<URL_DU_SERVICE>`. À défaut, par téléphone au
**09 72 10 17 21** (accueil MiniPavi), puis naviguer jusqu'au service.

## Aperçu (rendu ASCII vérifié par décodage du .vdt)

```
+----------------------------------------+
|                                        |
|          ####################          |  <- bande mosaïque (bleu)
|                                        |
|                                        |
|                                        |
|            HELLO                        |  <- jaune, double taille
|                                        |
|                                        |
|            WORLD                        |  <- cyan, double taille
|                                        |
|                                        |
|                                        |
|        Mon premier site Minitel        |  <- blanc clignotant
|                                        |
|      via MiniPavi - 40x24 caracteres   |  <- vert
|                                        |
|                                        |
|                                        |
|                                        |
|          ####################          |  <- bande mosaïque (magenta)
|                                        |
|                                        |
|   Tapez ENVOI pour recommencer         |  <- blanc
|                                        |
+----------------------------------------+
```
