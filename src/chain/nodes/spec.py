from pathlib import Path

from chain.state import State


def make_spec_node(llm):
    def spec_node(state: State) -> dict:
        prompt_systeme = (Path(__file__).parent.parent / "prompts" / "spec.md").read_text(encoding="utf-8")
        from langchain_core.messages import HumanMessage, SystemMessage
        reponse = llm.invoke([SystemMessage(content=prompt_systeme), HumanMessage(content=state["task"])])
        return {"spec": reponse.text}
    return spec_node
