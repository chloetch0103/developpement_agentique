import argparse
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from chain.graph import build_graph
from chain.llm import get_llm
from chain.storage import RunResult, save_run


def main():
    # 1. Récupération des arguments
    parser = argparse.ArgumentParser(description="Lance la chaîne d'agents sur une tâche et enregistre le résulta")
    parser.add_argument("--task", type=str, help="énoncé de la tâche", required=True)
    parser.add_argument("--max-attempts", type=int, help="Nombre maximal de tentatives", default=3)
    args = parser.parse_args()

    # 2. Chargement des données du .env
    maintenant = datetime.now()
    load_dotenv()
    provider = os.getenv("LLM_PROVIDER", "anthropic")
    model = os.getenv("LLM_MODEL")
    if not model:
        parser.error("LLM_MODEL doit être défini dans .env")
    nom_modele = model.replace(":", "-")

    # 3. Création de graphe
    llm = get_llm(provider, model)
    compiled_graph = build_graph(llm)

    # 4. Exécution du graphe
    debut = time.perf_counter()
    etat_final = compiled_graph.invoke({"task": args.task, "attempts": 0, "max_attempts": args.max_attempts})
    fin = time.perf_counter()

    # 5. Sauvegarde des données
    horodatage = maintenant.strftime("%Y-%m-%d_%H%M%S")
    dossier = Path("runs") / f"essai_{nom_modele}_{horodatage}" / args.task
    git_commit = subprocess.run(
                        ["git", "describe", "--always", "--dirty"],
                            check=False,
                            capture_output=True,
                            text=True,
                        ).stdout.strip() or "inconnu"
    result = RunResult(task=args.task, provider=provider, model=model, started_at=maintenant, git_commit=git_commit,
                       attempts=etat_final["attempts"], max_attempts=args.max_attempts, duration_s=fin - debut)
    save_run(etat_final, dossier, result)
    print(f"Résultat enregistré dans {dossier}")


if __name__ == "__main__":
    main()