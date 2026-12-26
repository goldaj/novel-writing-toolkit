# Généralisation des outils existants — P1-C.2

Décision : Novel Writing Toolkit est le fournisseur canonique des capacités littéraires. Aucun manuscrit, extrait inédit, fichier de puzzle, enregistrement ou modèle vocal importé. Le pipeline moderne et les tests historiques restent intacts.

## 1. Contrôles et préparation de manuscrits

Le workflow recommandé est toujours `manuscript_pipeline.py init/check/build/epub` (project.json). Les anciens scripts restent disponibles pour compatibilité. Nouveaux paramètres des capacités existantes :

```sh
python tools/manuscript_metrics.py /chemin/prive/roman.txt --name Mira --name Noa
python tools/prose_style_metrics.py /chemin/prive/roman.txt --tic "regard" --tic "comme si"
python tools/reflow_narrative_paragraphs.py /chemin/prive/roman.txt --minimum 14 --maximum 60 --preserve "Phrase à conserver."
python tools/assemble_manuscript.py --discover --draft-dir /chemin/sections --output /chemin/sortie.txt --manifest /chemin/manifest.txt --minimum-words 1
python tools/prepare_manuscript_sections.py --source /chemin/texte.txt --spec /chemin/spec.json --output-dir /chemin/sections
python tools/final_manuscript_qa.py /chemin/roman.txt --profile /chemin/qa.json
```

Le reflow est un comptage à blanc par défaut ; `--write` modifie explicitement les fichiers : examiner un diff et conserver une copie. Les listes de noms et exceptions textuelles initiales ne sont plus présumées universelles : les fournir explicitement. Les tics français historiques restent par défaut pour prose_style_metrics, remplaçables par `--tic` (répétable) ou `--no-tics`. Les tokenisations et calculs de longueur ne sont pas un score de qualité littéraire. La découverte d'assemblage conserve les noms chapter_XX/prologue/epilogue et titres français, minimum par défaut 0 en mode discover, 100000 en mode historique ; les sorties existantes nécessitent désormais --force. La préparation avec spec réutilise le découpage par marqueurs littéraux et le remplacement explicite du premier titre si demandé ; vérifier leur unicité dans le texte. Les anciennes règles fixes de préparation/QA/assemblage restent accessibles pour compatibilité, mais ne sont pas la voie générique.

Spec synthétique (liste JSON) :
```json
[
  {"file":"chapter_01.txt","start":"CHAPITRE 1","end":"CHAPITRE 2"},
  {"file":"chapter_02.txt","start":"CHAPITRE 2","end":null}
]
```

QA synthétique (chemin explicite, lecture seule) :
```json
{
  "headings":["CHAPITRE 1","CHAPITRE 2"],
  "heading_pattern":"^CHAPITRE [0-9]+$",
  "minimum_words":2,
  "words_per_page":360,
  "minimum_pages_exclusive":null,
  "required_phrases":[],
  "forbidden_phrases":[],
  "duplicate_paragraph_min_chars":60
}
```

Le compte lexical, SHA-256, doublons longs, espaces finaux, tabulations, occurrence des phrases et estimation de pages restent des contrôles mécaniques. La règle de longueur réelle dépend de la maquette. Les rapports peuvent être confidentiels.

## 2. DOCX et PDF locaux

```sh
python -m pip install -r requirements-editorial.txt
python tools/extract_docx_corpus.py /chemin/documents /chemin/corpus-neuf
python tools/render_pdf.py /chemin/livre.pdf --output-dir /chemin/qa-neuf --scale 1.6 --pairs /chemin/paires.json
```

DOCX : extraction document/tableaux, arborescence relative et manifeste, sans écrasement implicite ; dossier de sortie neuf hors du corpus. Les tableaux ne sont pas reconstitués visuellement et la conversion n'est pas une reproduction de la mise en page. PDF : fournir une liste de triples `[[2,3,"Ouverture"],[4,5,"Chapitre"]]` ; sans paires, pages seules. Pages à partir de 1, PNG de pages et doubles-pages, JPEG de 4 doubles-pages par contact, 2 colonnes. Le compositage et les dimensions des vignettes du script source sont conservés. Les règles métier de maquette et les contrôles de contenu du livre source restent locaux. Dossier neuf et PDF de confiance ; contrôler visuellement les PNG et les planches. Une recette prépresse et impression reste nécessaire.

## 3. Livre audio local

Le même découpage sans réécriture, la segmentation Kokoro (280 caractères maximum par défaut), la génération PCM mono 24 kHz avec les pauses historiques, l'encodage MP3 mono 64 kbit/s et l'assemblage M4B AAC 64 kbit/s à chapitres sont repris dans trois scripts. Fournir un manifeste local et un master UTF-8 ; aucune limite de 16 sections spécifique au roman source.

```json
{"title":"Livre fictif","parts":[
  {"id":"a","heading":"CHAPITRE 1 — A","text":"chapitres/a.txt","audio":"chapitres/a.mp3"},
  {"id":"b","heading":"CHAPITRE 2 — B","text":"chapitres/b.txt","audio":"chapitres/b.mp3"}
]}
```

Les chemins text/audio sont relatifs à --root, distincts et confinés au projet. Le master doit démarrer sur un en-tête reconnu et se recomposer exactement en UTF-8 ; le regexp original français est configurable avec --heading-pattern si besoin. La commande par défaut vérifie ; --write écrit les copies, --force autorise leur remplacement. Choisir les fichiers de confiance uniquement.

```sh
python tools/prepare_audiobook_chapters.py --root /chemin/livre-audio --manifest /chemin/livre-audio/manifest.json --source /chemin/master.txt --write
python tools/prepare_audiobook_chapters.py --root /chemin/livre-audio --manifest /chemin/livre-audio/manifest.json --source /chemin/master.txt --check
python -m pip install -r requirements-audiobook.txt
python tools/generate_audiobook_audio.py --root /chemin/livre-audio --manifest /chemin/livre-audio/manifest.json --chapter a --preview --device cpu
python tools/generate_audiobook_audio.py --root /chemin/livre-audio --manifest /chemin/livre-audio/manifest.json --all --device cpu
python tools/assemble_audiobook_m4b.py --root /chemin/livre-audio --manifest /chemin/livre-audio/manifest.json --check
python tools/assemble_audiobook_m4b.py --root /chemin/livre-audio --manifest /chemin/livre-audio/manifest.json --output /chemin/livre.m4b
```

FFmpeg/ffprobe doivent être présents sur PATH ; Kokoro et son modèle/voix locaux préinstallés, eSpeak et dépendances système nécessaires selon langue/OS. Le code fixe les modes offline Hugging Face/Transformers avant chargement : vérifier le cache, isoler le réseau si nécessaire, ne jamais transmettre de texte au serveur distant. Aucun téléchargement de modèle ni appel API lors des tests. La langue, voix, vitesse et CPU/CUDA sont configurables ; défauts historiques français f/ff_siwis. --preview écrit un MP3 distinct et limité à un extrait de 1300 caractères ; --all produit les fichiers du manifeste et saute les sorties existantes (force explicite). Préparer les voix et modèles conformément à leurs licences ; ne pas supposer que le moteur ou la prononciation fonctionne sur toutes les machines. Les tests de TTS utilisent un signal synthétique simulant la sortie du pipeline, pas une voix Kokoro réelle. L'assemblage ffprobe vérifie les chapitres M4B, pas la qualité d'écoute ni la compatibilité exhaustive des lecteurs.

## Provenance et compatibilité

- Métriques, style, reflow, DOCX et anciens scripts éditoriaux : code déjà présent sur [Novel Writing Toolkit 44500d4](https://github.com/goldaj/novel-writing-toolkit/tree/44500d443f333291cd869608aa695f38dc56f86b/tools), adaptations des paramètres et garde-fous.
- Audio : Résurrectés à la révision `2ddc81b71e8e8298dc4c478d4cbd31704350db07` ; `audiobook/tools/prepare_chapters.py` blob `3658deb58a02cc8319467e066e7ecc9b634ff307`, `generate_audio.py` blob `ecd1996e7e48fd5fd98cdd1813c14e8938a0bd1f`, `assemble_m4b.py` blob `d87d2065b93fa8e467b79756cc90067e603b972a`. Code fonctionnel seul, paramètres du roman et médias non repris.
- PDF : Le garçon et la libellule à la révision `f3a0fde51bce3324b8264407800fadf50ae9d002`, script `render_maquette_pdf_v3_1.py`, blob `db7afb46356f283f790c72058e6c232f0cb4d3ee`. Calculs repris sans maquette, texte, illustration ni paires spécifiques. Les scripts de validation métier et analyses liées aux énigmes ne sont pas copiés.
- Code du propriétaire généralisé sur son autorisation ; aucune nouvelle licence tierce ou de contenu n'est accordée. Vérifier les licences des dépendances/voix avant redistribution.

## Vérification

`python -m unittest discover -s tests -v` exécute les tests historiques et nouveaux. Les cas optionnels se sautent si dépendances absentes ; le workflow editorial-media installe explicitement python-docx, PDFium, Pillow et NumPy, vérifie FFmpeg et lance les tests avec des fixtures synthétiques. Le modèle Kokoro réel et les ouvrages de production ne sont pas testés ici. Ne pas supprimer d'outil source avant recette et validation de chaque projet.

Les propositions de nouveaux outils (profils unifiés supplémentaires, UI, contrôle prépresse approfondi) restent au backlog d'Agent Toolkit ; aucun outil inédit créé dans ce lot.

### Preuves de validation

Sur develop, commit `220da219c151af29dfd6fa278e2fdfaae401a6a0` : [workflow multimédia](https://github.com/goldaj/novel-writing-toolkit/actions/runs/51337314095) **94 tests réussis, aucun ignoré**, notamment DOCX synthétique, PDF et deux MP3 synthétiques assemblés en M4B avec deux chapitres vérifiés par ffprobe. Les [tests du pipeline](https://github.com/goldaj/novel-writing-toolkit/actions/runs/51337314152) et [tests Python 3.10/3.12](https://github.com/goldaj/novel-writing-toolkit/actions/runs/51337314114) ont également réussi. Première tentative multimédia interrompue faute de FFmpeg installé sur le runner ; installation explicite ajoutée puis contrôles réussis. Aucun modèle réel, ouvrage ou recette prépresse humaine testée.

## Compatibilité Windows du 26 décembre 2026

Les profils de QA appliquent le motif des titres sur une vue LF des fins de lignes CRLF. Le fichier, sa taille en octets, son empreinte et les autres contrôles restent bruts. Le rendu PDF ferme le document aussi en cas de paire invalide ou d’erreur de rendu. L’ancien mode sans profil est inchangé.

Sous Windows avec Python 3.11, requirements-editorial.txt, NumPy 2.2.6, FFmpeg et ffprobe, lancer `python -B -m unittest discover -s tests -v`. Sur les 94 tests initiaux, le témoin CRLF et la fermeture après refus d’une paire échouaient. Les 96 tests passent après correction, dont deux tests de régression. Fixtures fictives uniquement, sans voix réelle ni validation de livre. Pour revenir à la version précédente, épingler `91a4cf91f6738fc6d67cfa87d568a305a479c660` en tenant compte des deux limites Windows.
