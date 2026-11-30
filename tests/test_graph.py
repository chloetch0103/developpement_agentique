"""Tests de la structure du graphe, avec un faux LLM (aucun appel réseau)."""

import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from chain.graph import build_graph

SPEC_FACTICE = "# Spécification : fizzbuzz"


@pytest.fixture
def graph():
    return build_graph(FakeListChatModel(responses=[SPEC_FACTICE]))


def etat_initial(max_attempts: int) -> dict:
    return {"task": "fizzbuzz", "attempts": 0, "max_attempts": max_attempts}


def test_boucle_s_arrete_apres_deux_tentatives(graph):
    etat_final = graph.invoke(etat_initial(max_attempts=2))

    assert etat_final["attempts"] == 2


def test_max_attempts_est_respecte(graph):
    etat_final = graph.invoke(etat_initial(max_attempts=3))

    assert etat_final["attempts"] == 3


def test_ordre_execution_noeuds(graph):
    noeuds_executes = [nom for etape in graph.stream(etat_initial(max_attempts=2)) for nom in etape]

    assert noeuds_executes == ["spec", "coder", "fake_runner", "coder", "fake_runner"]


def test_la_spec_vient_du_modele_injecte(graph):
    etat_final = graph.invoke(etat_initial(max_attempts=1))

    assert etat_final["spec"] == SPEC_FACTICE