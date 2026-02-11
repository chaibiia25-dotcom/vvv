# VVV — Task Manager CLI

`vvv` est un mini projet Python construit comme une base **propre, testée et maintenable** pour gérer des tâches locales depuis la ligne de commande.

## Fonctionnalités

- Ajout de tâche (`add`)
- Liste des tâches (`list`)
- Marquage terminé (`done`)
- Suppression (`remove`)
- Persistance JSON locale
- Interface CLI claire en français et en arabe (`--lang fr|ar`)

## Structure du projet

```text
.
├── pyproject.toml
├── README.md
├── src/
│   └── vvv/
│       ├── __init__.py
│       ├── cli.py
│       └── core.py
└── tests/
    ├── test_cli.py
    └── test_core.py
```

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

## Usage (interface)

### Ajouter une tâche

```bash
vvv --lang fr add "Préparer la release"
# ou
vvv --lang ar add "تحضير الإصدار"
```

### Lister les tâches

```bash
vvv --lang fr list
# ou
vvv --lang ar list
```

### Marquer terminé

```bash
vvv --lang fr done <task_id>
# ou
vvv --lang ar done <task_id>
```

### Supprimer

```bash
vvv --lang fr remove <task_id>
# ou
vvv --lang ar remove <task_id>
```

> Astuce: utilisez `vvv --help` pour afficher les commandes, avec exemples.

Langue de l'interface:
- `--lang fr` : messages en français (défaut)
- `--lang ar` : messages en arabe

## Qualité logicielle

Le projet inclut :

- `pytest`
- `ruff` pour le lint
- `mypy` en mode strict

Commandes utiles :

```bash
pytest
ruff check .
mypy src tests
```

Si `pytest-cov` est installé, vous pouvez aussi lancer :

```bash
pytest --cov=vvv --cov-report=term-missing
```

## Vision “projet pro”

- Logique métier isolée (`core.py`)
- Interface CLI claire (`cli.py`)
- Tests unitaires et de comportement CLI
- Convention de packaging moderne (`pyproject.toml`)
