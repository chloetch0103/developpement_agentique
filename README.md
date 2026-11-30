# Développement Agentique

[![Tests](https://github.com/chloetch0103/developpement_agentique/actions/workflows/ci.yml/badge.svg)](https://github.com/chloetch0103/developpement_agentique/actions/workflows/ci.yml)

Chaîne de développement multi-agents construite avec [LangGraph](https://langchain-ai.github.io/langgraph/) : un agent rédige une spécification, un autre écrit le code, chaque proposition est validée en exécutant pytest, et un agent relecteur analyse les échecs pour guider la correction.

L'objectif est de **mesurer** la fiabilité de la chaîne : taux de réussite sur un banc d'essai de tâches, au premier essai et après correction, en comparant un modèle via API (Claude) et un modèle local (Ollama).

> 🚧 Projet en cours : l'agent de spécification est branché, les agents coder et reviewer arrivent.

## Architecture visée

```mermaid
flowchart LR
    T([Tâche]) --> S[Spec<br/>LLM]
    S --> C[Coder<br/>LLM]
    C --> R[Runner pytest<br/>sans LLM]
    R -- tests OK --> F([Fin])
    R -- échec --> V[Reviewer<br/>LLM]
    V -- feedback --> C
```

| Nœud | Lit | Écrit | Rôle | État |
|---|---|---|---|---|
| `spec` | tâche | spécification | Transforme l'énoncé en spécification structurée | ✅ |
| `coder` | spécification, feedback | code, tests | Écrit le code et ses tests | 🚧 |
| `runner` | code, tests | résultat des tests | Exécute pytest dans un sous-processus isolé, avec timeout | 🚧 |
| `reviewer` | code, résultat | feedback | Analyse l'échec et propose des corrections | ⏳ |

La boucle de correction est limitée par `max_attempts`.

### Choix de conception

- **Le modèle est injecté dans les nœuds** (`make_spec_node(llm)`) : le même code tourne avec Claude, Ollama ou un faux modèle dans les tests.
- **La configuration est lue une seule fois**, dans le script de lancement. Les modules reçoivent des paramètres et ne lisent jamais l'environnement.
- **Le runner n'est pas un agent** : la validation est déterministe (pytest) et ne dépend pas d'un LLM.
- **Les prompts sont versionnés** dans `src/chain/prompts/`, et chaque lancement enregistre le commit git utilisé.

## Installation

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows (PowerShell)
# source .venv/bin/activate       # macOS / Linux
pip install -e ".[dev]"
```

Créer un fichier `.env` à la racine (voir `.env.example`) :

```
ANTHROPIC_API_KEY=sk-ant-...
LLM_PROVIDER=anthropic            # ou ollama
LLM_MODEL=claude-haiku-5-5        # ou qwen2.5-coder:7b
```

Pour Ollama : installer [Ollama](https://ollama.com), puis `ollama pull qwen2.5-coder:7b`.

## Utilisation

```bash
python scripts/run_task.py --task fizzbuzz --max-attempts 3
```

Chaque lancement est enregistré dans `runs/<horodatage>_<modèle>/<tâche>/` :

```
task.md            # énoncé
spec.md            # spécification produite
solution.py        # code produit
test_solution.py   # tests produits
result.json        # modèle, commit git, tentatives, durée, réussite, tokens
```

## Tests

```bash
ruff check .
pytest
```

La CI GitHub Actions lance les mêmes commandes à chaque push et pull request. Elle n'appelle jamais de vrai LLM : les tests utilisent `FakeListChatModel`.

## Structure

```
src/chain/
├── graph.py        # construction du graphe LangGraph
├── state.py        # état partagé entre les nœuds
├── llm.py          # choix du modèle (Anthropic ou Ollama)
├── sandbox.py      # exécution isolée de pytest
├── storage.py      # sauvegarde des lancements
├── nodes/
│   └── spec.py     # agent de spécification
└── prompts/
    └── spec.md     # prompt système de l'agent spec
scripts/
└── run_task.py     # lance la chaîne sur une tâche
tests/              # tests du pipeline
```

## Premières observations

Agent spec seul, sur la tâche « fizzbuzz », un lancement par modèle. Ce sont des observations qualitatives, pas encore une mesure.

**Itération sur le prompt.** La première version laissait le modèle inventer des règles absentes de l'énoncé (exceptions sur les valeurs négatives et les booléens) et changer de titres d'un lancement à l'autre. La version actuelle impose un gabarit et une section "Hypothèses" où le modèle doit signaler ses choix.

| | Claude (prompt v1) | Ollama (prompt v2) | Claude (prompt v2) |
|---|---|---|---|
| Gabarit respecté | non | oui | oui |
| Règles inventées présentées comme exigences | oui (`ValueError`, `TypeError`) | oui (`ValueError`) | non |
| Hypothèses explicites | — | mal utilisées | oui, justifiées |
| Cohérence interne | bonne | contradiction sur `n = 0` | une petite imprécision |

Le modèle local respecte la **forme** (le gabarit) mais se trompe sur le **fond** (la cohérence). La forme peut se vérifier automatiquement, le fond seulement par les tests.

## Feuille de route

- [x] Squelette du graphe et boucle de correction
- [x] Exécution isolée de pytest avec timeout
- [x] Choix du modèle (Claude / Ollama) et sauvegarde des lancements
- [x] Agent spec
- [ ] Agent coder et branchement du runner
- [ ] Agent reviewer
- [ ] Banc d'essai avec tests cachés et mesure du taux de réussite
- [ ] Comparaison chiffrée Claude / Ollama

## Limites

- L'exécution en sous-processus n'est pas un vrai bac à sable de sécurité : le code généré pourrait accéder aux fichiers ou au réseau. Piste : l'exécuter dans un conteneur Docker.
- Les modèles Claude récents n'acceptent pas le paramètre `temperature` : les résultats varient d'un lancement à l'autre. Le benchmark lancera chaque tâche plusieurs fois.