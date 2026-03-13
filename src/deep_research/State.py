import operator
from typing import Annotated, Optional
from langchain_core.messages import MessageLikeRepresentation
from langgraph.graph import MessagesState
from pydantic import BaseModel, Field


def override_reducer(current_value, new_value):
    # {"type": "override", "value": [...]}
    # 如果符合这个格式，它就判定：“用户想掀桌子重来，把旧数据扔掉。”
    if isinstance(new_value, dict) and new_value.get("type") == "override":
        return current_value.get("value", new_value)
    return operator.add(current_value, new_value)

class AgentState(MessagesState):
    supervisor_messages: Annotated[list[MessageLikeRepresentation], override_reducer]
    research_brief: Optional[str]
    raw_notes: Annotated[list[str], override_reducer] = []
    notes: Annotated[list[str], override_reducer] = []
    final_report: str


class ResearchQuestion(BaseModel):
    """Research question and brief for guiding research."""

    research_brief: str = Field(
        description="A research question that will be used to guide the research.",
    )