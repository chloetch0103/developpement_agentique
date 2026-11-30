from langgraph.graph import END, START, StateGraph

from chain.nodes.spec import make_spec_node
from chain.state import State


def coder_node(state: State) -> dict:
    return {"code": f"# code basé sur {state['spec']}"}


def fake_runner_node(state: State) -> dict:
    attempts = state.get("attempts", 0)
    return {"attempts": attempts + 1}


def attempts_conditions(state: State) -> str:
    attempts = state.get("attempts", 0)
    if attempts < state["max_attempts"]:
        return "coder"
    return END


def build_graph(llm):
    builder = StateGraph(State)
    builder.add_node("spec", make_spec_node(llm))
    builder.add_node("coder", coder_node)
    builder.add_node("fake_runner", fake_runner_node)
    builder.add_edge(START, "spec")
    builder.add_edge("spec", "coder")
    builder.add_edge("coder", "fake_runner")
    builder.add_conditional_edges("fake_runner", attempts_conditions, ["coder", END])

    return builder.compile()
