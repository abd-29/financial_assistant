# Financial Assistant

Assistant financier local : Python, SQLite, Ollama et Streamlit.

## Installation

Installer [uv](https://docs.astral.sh/uv/) et [Ollama](https://ollama.com/), puis :

```bash
uv sync
ollama pull qwen3:4b
```

Démarrer Ollama si nécessaire (`ollama serve` dans un terminal séparé).

```bash
uv run streamlit run app.py
```

Pour les notebooks, sélectionner le noyau Python de `.venv` dans VS Code ou Jupyter.

## Organisation

```text
app.py                       Interface Streamlit
src/financial_assistant/
    database.py              Connexion SQLite en lecture seule
    repository.py            Requêtes SQL paramétrées
    tools.py                 Fonctions métier
    llm.py                   Point d'intégration Ollama (à compléter)
notebooks/                   Exercices Function Calling et Text-to-SQL
scripts/seed_database.py     Génération des données
data/schema.sql             Schéma relationnel
data/finance.db             Base préremplie
tests/                      Tests unitaires
.github/workflows/ci.yml    CI GitHub Actions
```

## Données

100 clients fictifs, 200 portefeuilles, 10 000 transactions et 5 actifs. Les montants
sont stockés en centimes EUR, les dates sont au format ISO et les prix sont fictifs
et fixes. Les transactions couvrent janvier à décembre 2026 (jusqu'au 3 décembre).
Le solde espèces est calculé à partir des dépôts moins les retraits et achats.
La valorisation ajoute la valeur des positions. Les retraits ne sont pas assimilés
à des dépenses de consommation ; aucun revenu salarial ni historique de prix n'est simulé.

La base est fournie. Pour la régénérer, déplacer d'abord `data/finance.db`, puis :

```bash
uv run python scripts/seed_database.py
```

## Expérimentation

Commencer par `notebooks/01_function_calling.ipynb`. Les fonctions métier sont
opérationnelles. Il reste à déclarer les outils, appeler Ollama, exécuter les appels
autorisés puis transmettre les résultats au modèle. Reporter ensuite le code dans
`llm.py` : Streamlit appelle déjà `ask()`.

Le deuxième notebook reprend Text-to-SQL. Il utilise une base SQLite en mémoire
contenant uniquement les données d'un client, sans accès à la base principale.

Questions : quel est mon solde ? Quelles sont mes trois dernières transactions ?
Quels actifs ai-je ? Quelle est la valorisation totale ? Quels sont mes retraits en novembre ?

## Contrôles

```bash
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
uv run mypy src scripts
```

GitHub Actions lance ces contrôles sur chaque push et pull request. Le premier
`uv sync` génère `uv.lock` : le versionner ensuite. Le verrou n'a pas pu être généré
hors ligne lors de la préparation du dépôt.

## Limites

La sélection du client dans Streamlit simule une session, sans authentification réelle.
Ne pas déployer cette démonstration avec des données personnelles. Le chatbot ne
répond pas encore avec Ollama : le point d'intégration est volontairement laissé à compléter.
SQLite suffit ici ; aucun serveur de base de données ni FastAPI n'est nécessaire.
