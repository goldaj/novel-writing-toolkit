# Contexte ChatGPT pour Novel Writing Toolkit

**Initialisé le 2026-10-24. Couverture : partielle, sauf les sources originales référencées explicitement.** Codex doit lire ce fichier après `AGENTS.md` et avant toute reprise du projet. Une mémoire reconstruite n'est pas la totalité du chat.

## Projet confirmé par le dépôt
- Dépôt : `goldaj/novel-writing-toolkit`.
- Objet : Scripts Python de préparation, extraction, assemblage, métriques, mise en paragraphes et contrôle qualité pour manuscrits, extraits d'un atelier littéraire privé.
- Contraintes : Ne jamais publier roman, brouillons, corpus privés, exports de conversations personnels, chemins Windows individuels ou secrets. Tester progressivement les scripts avant de promettre une bibliothèque générique.
- Validation : Python 3.10+ ; inspecter les scripts `tools/*.py` et leurs options `--help` quand disponibles ; les chemins hérités peuvent être à corriger.

## Échanges attestés ou sources à lire

2026-10-18 — Assistant, résumé reconstruit, non verbatim : extraction des outils éditoriaux vers un dépôt public séparé des manuscrits privés.

Les conversations du roman et les textes littéraires privés ne doivent PAS être copiés dans ce dépôt public, même pour aider Codex.

2026-10-24 — Utilisateur (verbatim, heure non vérifiable) : « je te demande de lire mes repo git où tu es le dernier utilisateur, de rajouter un AGENTS.md pertinent s'il n'y en a pas. Mais en plus, tu rajoutera un document repérable par codex (peut être le référencer dans le AGENTS.md justement ?) où tu mets l'intégralité de nos échanges liés à ce projet. Mes questions, tes réponses (de sorte à les différencier) et les horodatages si tu les as. »

## Limites de couverture, fidélité et mise à jour
- Les passages marqués `verbatim` sont des extraits exacts disponibles dans le contexte ; les résumés ne doivent **jamais** être cités comme du dialogue mot pour mot. Aucune réponse complète de l'assistant n'a été inventée.
- Pour obtenir l'intégralité des questions, réponses et horodatages : intégrer un export authentique des conversations pertinentes ; conserver l'ordre et le rôle des messages, et expurger avant publication les éléments sensibles et hors projet.
- En intervention future, ajouter en bas les nouveaux dialogues sourcés et les décisions vérifiées, sans effacer les entrées précédentes. Ce journal et `AGENTS.md` sont versionnés dans Git.

## 2026-10-24 — Revue parallèle multi-dépôts, heure non attestée

**Utilisateur (verbatim)** :

> tu vois tout le boulot qu'on a fait sur la conversation Avancement projets codex ?
> Tu vas refaire la même chose sur TOUT mon repo git. Tu vas commencer par les projets les plus gros, regarder ce que tu peux faire dessus et le faire sur ta branch (même consignes que sur l'autre conversation).
> Tu vas ensuite me faire un rapport très succint des projets que t'as touché et de ce que t'as avancé dessus.
> Amuse toi !

**Assistant (résumé reconstruit, non verbatim)** : Outil de manuscrit rendu générique (dossiers d'entrée, chemin de sortie, manifeste au bon nom), tests synthétiques et CI. Branche `chatgpt/review-20261024` uniquement, aucun changement direct de `main`.

**Validation :** consulter les checks de la PR. Les tests n'ont pas été exécutés localement. Confiance élevée dans la portée du correctif ciblé, validation fonctionnelle complète non attestée. Codex doit relire et tester avant intégration.

## Intervention du 2026-10-29

- Utilisateur (verbatim, heure précise indisponible) : « Continue en boucle de chercher de nouveaux sujets ».
- Assistant (résumé reconstruit, non verbatim) : sélection du dépôt `novel-writing-toolkit` après inventaire de plusieurs projets ; décision d'ajouter une expérience générique d'assemblage et QA sans importer les manuscrits privés et sans casser les utilitaires historiques.
- Code ajouté : `tools/manuscript_pipeline.py` ; tests : `tests/test_manuscript_pipeline.py` ; CI : `.github/workflows/python-tests.yml` ; guide : `docs/GENERIC_WORKFLOW.md`. CLI `init`, `check`, `build`, rapports QA et contrôle de sécurité des chemins.
- Tests CI de la première itération : un test négatif incorrect a été identifié et corrigé. Exécution suivante du commit 9c10f18a6e8df574b267d0d0790828d761bc5cbd : **succès** sur GitHub Actions (https://github.com/goldaj/novel-writing-toolkit/actions/runs/40845795041). Suivre les CI des commits ultérieurs avant fusion.
- Limitations : pas de navigation locale ni de rapport HTML, pas de migration des anciens scripts, pas de manuscrit réel testé. Aucune transcription complète des anciennes conversations n'est disponible. Voir le guide pour la passation.

## Intervention 2026-10-29 — format EPUB 3 (résumé non verbatim)

- Demande utilisateur : continuer en chaîne les améliorations GitHub et documenter systématiquement pour Codex. Le présent travail porte sur un nouvel export lisible pour les projets littéraires, sans utilisation des manuscrits privés.
- Audit : branche `main`, PR #1 de revue, PR #2 `feat/generic-manuscript-workflow-20261029` et CI du parent en succès. Branche empilée `feat/epub-export-manuscript-20261029`, sans modification du workflow de base ni des anciens scripts.
- Livraison : `tools/epub_export.py`, commande `epub` réutilisant les validations de `tools/manuscript_pipeline.py`, export EPUB 3 XML/XHTML/ZIP avec table des matières, tests synthétiques et documentation `docs/EPUB_EXPORT.md`.
- Validation : tests et workflow intégrés ; **CI de la nouvelle branche et compatibilité réelle Calibre/liseuse/EPUBCheck à vérifier** avant d'affirmer qu'un EPUB a été qualifié sur lecteur. Aucun texte personnel ni contenu littéraire privé committé.
- Prochaines étapes : vérifier les checks, tester l'EPUB sur une liseuse, puis ajouter styles/couverture optionnels si utile. Préserver la confidentialité et ne pas fusionner les PR empilées dans le désordre.

## 2026-11-02 — Analyse d'impact causal d'une révision

**Utilisateur (verbatim, extraits de la présente conversation ; heure exacte non attestée) :** « le personnage est petit et mal traité, sur la prochaine version il devient grand. Est-ce que c'est encore raisonnable qu'il soit maltraité ? Est-ce qu'une justification a remplacé celle qui a été supprimée ? Par exemple, peut être qu'il est maintenant décrit comme chétif. » Et : « ses yeux passent de vert à bleu -> on n'exploite pas cette information, donc aucun impact. » Demande de repérer aussi les effets apparaissant plusieurs dizaines ou centaines de pages plus tard.

**Assistant (résumé non verbatim) :** implémentation sur branche isolée d'un moteur d'examen des révisions, recherche d'échos éloignés, graphes de causalité à justifications alternatives et relecture IA optionnelle avec preuve de source. Protocole synthétique et tests, sans texte privé. Les résultats sémantiques et la complétude d'une analyse de roman réel ne sont **pas** garantis ; aucun appel à l'API réelle n'a été validé par la CI.

## 2026-11-02 — Mémoire narrative et recherche IA locale

**Utilisateur (verbatim, heure exacte non attestée)** : « 1/ rajoute toute cette analyse dans le projet de toolkit. 2/ Transforme l'étude narrative que t'as fait sur résurrectés pour qu'elle rentre dans le format attendu par le toolkit ».

**Assistant (résumé reconstruit, non verbatim)** : documentation comparative de moteurs locaux et extraction sourcée, proposition Ollama + LangExtract à tester, ajout d'un adaptateur standard-library d'événements et liens causaux vers le format `dossier` existant. Aucune donnée du roman privé copiée dans ce dépôt. Résurrectés est converti et conservé dans son propre dépôt privé ; aucune IA locale intégrée lors de cette étape.


## 2026-11-12 — Narrative Intelligence Engine v1

- Utilisateur (résumé reconstruit, non verbatim) : demande un chantier de développement professionnel profond sur la mémoire narrative, avec réflexion de Product Owner et revue pluridisciplinaire.
- Assistant (résumé non verbatim) : création d'un moteur déterministe et local de mémoire narrative, connaissances différenciées, faits temporels, causalité avec alternatives, propagation des révisions et rapports HTML/JSON. Travail isolé dans feat/narrative-intelligence-engine-v1-20261112. Les données et textes privés de Résurrectés ne sont pas intégrés au dépôt public.
- Limites : extraction sémantique automatique et IA locale non livrées, validation sur un roman long à réaliser ; ne pas transformer les tests synthétiques en preuve de compréhension littéraire.

## 2026-11-12 — Reprise, revue éditoriale et candidat d'annotation IA locale

- Utilisateur (verbatim) : « T'as crash, reprends et continue jusqu'à terminer entièrement ».
- Assistant (résumé reconstruit, non verbatim) : contrôle du code et des CI de la PR #6, renforcement de l'évaluation à trois états, gestion d'un ordre temporel partiel et contradictoire, ajout d'une boucle de revue avec notes exportables/réimportables et empreintes d'alerte. Ajout d'un extracteur facultatif via Ollama loopback, citations candidates vérifiées et tests simulés sans vrai manuscrit.
- La qualification de l'adaptateur Résurrectés est traitée dans son dépôt privé et demeure distincte du succès des tests publics. Aucun texte du roman n'a été copié ici.


## 2026-11-13 — Finalisation du workflow de mémoire assistée

- Utilisateur (verbatim, heure non vérifiable) : « T'as crash, reprends. »
- Assistant (résumé reconstruit, non verbatim) : reprise de la branche de Narrative Intelligence, contrôle des CI et ajout du circuit human-in-the-loop tools/narrative_curator.py. Les propositions d'un modèle local sont refusées par défaut, leur bloc source et sa citation sont revérifiés, puis seules les annotations structurées explicitement approuvées sont ajoutées dans une nouvelle mémoire ; personnages, faits, connaissances et relations causales sont pris en charge.
- Robustesse : calcul des relations en ordre topologique pour supporter plus de 1200 événements liés sans récursion profonde, tests de non-écrasement et traçabilité, documentation de démarrage complète. Le modèle local est testé avec simulateurs uniquement : aucune précision éditoriale sur œuvre réelle ni modèle Ollama réel n'est revendiquée.
- État Git : la PR #6 avait déjà été fusionnée en main le 13 novembre 2026 vers 05:12 UTC, avant ces nouveaux correctifs. Les changements post-fusion doivent être intégrés dans une nouvelle PR basée sur la version courante de main, sans forcer ni réécrire l'historique.

## 2026-12-26 — Portabilité des contrôles

Couverture partielle, résumés non verbatim, heures non disponibles. Aucune donnée privée de projet.

- **Utilisateur** — Étendre la passe de parité aux autres projets et fusionner les travaux validés.
- **Assistant** — Deux erreurs reproduites sur exemples neutres sous Windows. Correction de la lecture des titres CRLF par profil et de la fermeture des PDF après refus. [Protocole](LOCAL_EDITORIAL_MEDIA.md).
