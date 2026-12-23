# AGENTS.md — Novel Writing Toolkit

## Avant de travailler
1. Lire `README.md` et les documents techniques pertinents, puis **`docs/CHATGPT_PROJECT_HISTORY.md`** pour les demandes, décisions et lacunes du contexte.
2. Scripts Python de préparation, extraction, assemblage, métriques, mise en paragraphes et contrôle qualité pour manuscrits, extraits d'un atelier littéraire privé.
3. Ne jamais publier roman, brouillons, corpus privés, exports de conversations personnels, chemins Windows individuels ou secrets. Tester progressivement les scripts avant de promettre une bibliothèque générique.

## Exécution et vérification
- Python 3.10+ ; inspecter les scripts `tools/*.py` et leurs options `--help` quand disponibles ; les chemins hérités peuvent être à corriger.
- Utiliser de petites modifications contrôlables. Ne pas écraser ni supprimer des fichiers ou anciennes versions sans demande explicite.
- Distinguer hypothèses, code présent, essais effectivement exécutés et éléments encore à valider.

## Passation à Codex et archivage permanent
- **Document de référence de la conversation :** `docs/CHATGPT_PROJECT_HISTORY.md` ; il peut être incomplet et le dit explicitement.
- Après chaque intervention, mettre à jour ce document si une décision, une contrainte, une étape ou un nouveau contexte pertinent change. Référencer les nouveaux messages de l'utilisateur et de l'assistant lorsque leur texte exact est accessible.
- Format : date ISO et fuseau si connus, rôle `Utilisateur` ou `Assistant`, mention `verbatim` seulement pour un texte exact. Sinon `résumé reconstruit, non verbatim`. Ne pas inventer d'heure ni de citation.
- Si l'historique intégral n'est pas disponible, le signaler et demander un export réel plutôt que fabriquer une transcription. Préserver les exports existants sans les réécrire.
- Exclure secrets, identifiants, données personnelles et contenus non destinés à la publication. Le niveau de visibilité de ce dépôt s'applique aussi aux documents ajoutés.

## Nouvelle architecture (29/10/2026)

Le `tools/manuscript_pipeline.py` est la voie générique recommandée pour créer, valider et assembler les nouveaux projets. Lire `docs/GENERIC_WORKFLOW.md` avant toute modification. Les anciens scripts restent liés à leur projet d'origine, ne pas les supprimer ni les modifier en masse.

- Tests synthétiques : `python -m unittest discover -s tests -v` (Python 3.10 et 3.12 via CI).
- Préserver les manuscrits, rapports et dossiers de travail personnels *hors* du dépôt public.
- La CLI refuse les chemins qui sortent du dossier du manuscrit et l'écrasement silencieux de sections.
- Ne pas prétendre qu'une IA écrit ou corrige les textes : il s'agit d'un assembleur et de contrôles déterministes, sans appel réseau.
- Priorités de reprise : interface locale, profils éditoriaux, migration progressive des utilitaires historiques ; voir `docs/GENERIC_WORKFLOW.md`.

## Branche de l'export EPUB 3 (29 octobre 2026)

- Base : `feat/generic-manuscript-workflow-20261029` (PR #2), branche : `feat/epub-export-manuscript-20261029`. PR empilée, pas de fusion avant la base. Vérifier aussi la PR #1 et la CI avant reprise.
- `tools/manuscript_pipeline.py epub <projet>` : passe impérativement par l'inspection des sections, utilise les garde-fous `safe_output` et construit un EPUB sans dépendance ni réseau.
- `tools/epub_export.py` : ZIP EPUB 3, `mimetype` non compressé en premier, OPF/nav XHTML, paragraphes et sous-titres simples, échappement XML et écriture atomique.
- `tests/test_epub_export.py` : archive complète, table des matières, `spine`, Unicode et XML, `--force`, chemins interdits et QA bloquante.
- Lancement : `python -m unittest discover -s tests -v` ; ouvrir un export **synthétique** sur Calibre et EPUBCheck pour contrôle externe. CI non synonyme de compatibilité liseuse.
- Lire `docs/EPUB_EXPORT.md`, respecter la confidentialité absolue des manuscrits et ne jamais committer des exports réels ni convertir des projets privés de l'utilisateur dans cette branche.

## Narrative Impact (2026-11-02)

Lire `docs/NARRATIVE_IMPACT.md`. L'objectif est la **cohérence causale**, pas un simple diff. Ne pas confondre corrélation lexicale, lien déclaré par l'auteur et hypothèse IA. Le consentement `--allow-upload` est obligatoire avant tout transfert de manuscrit via API ; ne jamais introduire clé, corpus privé ou rapport littéraire dans Git public. Les tests IA utilisent des doubles et ne prouvent pas l'exactitude d'une interprétation littéraire. Les vrais manuscrits ne doivent pas être corrigés automatiquement sur la seule base du rapport.

## Étude IA locale et convertisseur de mémoire (2026-11-02)

Lire `docs/LOCAL_NARRATIVE_AI_RESEARCH.md` avant d'ajouter une IA ou modifier `tools/chronology_to_dossier.py`. **Ollama + LangExtract est une hypothèse à benchmarker, pas une intégration livrée**. Distinguer mémoire déclarative v1, source textuelle, événements, connaissances individuelles et causalité. Les données privées de Résurrectés restent exclusivement dans son dépôt privé. Tester l'adaptateur avec `tests/test_chronology_to_dossier.py`, fichiers synthétiques seulement. Ne pas prétendre qu'une baseline avec valeurs `before=after` détecte les changements sémantiques. Aucune transmission réseau ou intégration de modèle sans accord du propriétaire.


## Narrative Intelligence Engine (12 novembre 2026)

Lire docs/NARRATIVE_INTELLIGENCE_ENGINE.md avant évolution. Les faits, connaissances et liens de causalité sont annotés et sourcés, pas inférés comme certitudes par proximité lexicale. Ne jamais confondre absence d'alerte et cohérence prouvée. Aucun texte ou mémoire de Résurrectés ne doit entrer dans ce dépôt public. Les exports d'analyse de livres réels restent hors de Git. Préserver les CLI historiques.

## Extraction locale non autoritative

L'extracteur facultatif tools/narrative_local_assist.py ne doit jamais transmettre de manuscrit à un fournisseur distant, même en cas de redirection. Conserver l'autorisation explicite --allow-local-model et le refus de toute URL autre que loopback. Il n'alimente pas automatiquement la mémoire validée : toute proposition doit être sourcée et revue par l'auteur. Ne pas prétendre qu'un test simulé vaut test sur Ollama réel.


## Curation human-in-the-loop (2026-11-13)

L'extraction locale ne constitue JAMAIS une insertion automatique : toute annotation acceptée doit passer par tools/narrative_curator.py avec une décision explicite, la source reconnue et la validation complète de narrative_memory.py. Par défaut, toutes les suggestions sont ignorées. Ne pas écraser la mémoire de l'auteur, le manuscrit ou un rapport existant sans demande explicite. Respecter les bornes des documents et reconstruire le SHA du bloc d'origine pour les nouveaux candidats. Les décisions de classement d'alertes et les décisions d'acceptation des propositions IA sont deux formats différents.

## Socle commun des agents — pilote

Charger le référentiel commun privé du propriétaire à une révision approuvée via accès autorisé ou installation locale. Utiliser context-bootstrap, regression-testing, code-review et agent-handoff selon la mission. Les règles locales, la confidentialité des manuscrits et les validations explicites priment. Signaler tout accès indisponible ; ne pas publier le contenu privé.


## Fournisseur autonome — P1-C.2

Agent Toolkit référence ce dépôt, qui demeure propriétaire de ses implémentations littéraires. Lire docs/LOCAL_EDITORIAL_MEDIA.md, fournir chemins et profils explicites, ne jamais ajouter un manuscrit privé ou des ressources propres à une œuvre. Utiliser uniquement des fixtures synthétiques, aucun appel de modèle externe dans les tests. Préserver les contrats historiques, documenter toute divergence, tester les outils optionnels avec leurs dépendances. Intégrer develop puis main après CI verte et actualiser la révision, les capacités et limites dans Agent Toolkit. Les consommateurs gardent leurs propres adaptateurs jusqu'à recette autorisée.
