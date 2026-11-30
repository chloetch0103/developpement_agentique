import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path


@dataclass
class RunResult:
    task: str
    provider: str
    model: str
    started_at: datetime
    git_commit: str
    attempts: int
    max_attempts: int
    duration_s: float
    passed: bool | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None


FICHIERS = {"task": "task.md", "spec": "spec.md", "code": "solution.py", "tests": "test_solution.py"}


def save_run(etat_final: dict, dossier: Path, donnees: RunResult) -> None:
    dossier.mkdir(parents=True, exist_ok=True)

    # 1. Sauvegarde des données du graphe
    for champ, nom_fichier in FICHIERS.items():
        valeur = etat_final.get(champ)
        if valeur is not None:
            (dossier / nom_fichier).write_text(str(valeur), encoding="utf-8")

    # 2. Sauvegarde des données des résultats
    contenu = json.dumps(asdict(donnees), indent=2, ensure_ascii=False, default=str)
    fichier = dossier / "result.json"
    fichier.write_text(contenu, encoding="utf-8")

