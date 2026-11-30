"""Tests de la sauvegarde des lancements."""

import json
from datetime import datetime

from chain.storage import RunResult, save_run


def faire_resultat(**modifications) -> RunResult:
    valeurs = {
        "task": "fizzbuzz",
        "provider": "anthropic",
        "model": "claude-haiku-5-5",
        "started_at": datetime(2026, 11, 29, 22, 8, 0),
        "git_commit": "a1b2c3d",
        "attempts": 2,
        "max_attempts": 3,
        "duration_s": 14.2,
    }
    valeurs.update(modifications)
    return RunResult(**valeurs)


def test_ecrit_chaque_champ_dans_son_fichier(tmp_path):
    etat = {"task": "Énoncé", "spec": "# Spec", "code": "def f(): ...", "tests": "def test_f(): ..."}

    save_run(etat, tmp_path, faire_resultat())

    assert (tmp_path / "task.md").read_text(encoding="utf-8") == "Énoncé"
    assert (tmp_path / "spec.md").read_text(encoding="utf-8") == "# Spec"
    assert (tmp_path / "solution.py").read_text(encoding="utf-8") == "def f(): ..."
    assert (tmp_path / "test_solution.py").read_text(encoding="utf-8") == "def test_f(): ..."


def test_result_json_se_relit(tmp_path):
    save_run({"task": "fizzbuzz"}, tmp_path, faire_resultat(passed=True))

    resultat = json.loads((tmp_path / "result.json").read_text(encoding="utf-8"))

    assert resultat["model"] == "claude-haiku-5-5"
    assert resultat["attempts"] == 2
    assert resultat["passed"] is True
    assert resultat["input_tokens"] is None  # pas encore mesuré
    assert resultat["started_at"].startswith("2026-11-29")


def test_champ_absent_de_l_etat_ne_plante_pas(tmp_path):
    save_run({"task": "fizzbuzz", "spec": "# Spec"}, tmp_path, faire_resultat())

    assert (tmp_path / "spec.md").exists()
    assert not (tmp_path / "solution.py").exists()


def test_cree_les_dossiers_intermediaires(tmp_path):
    dossier = tmp_path / "runs" / "2026-11-29_220800_claude" / "fizzbuzz"

    save_run({"task": "fizzbuzz"}, dossier, faire_resultat())

    assert (dossier / "result.json").exists()