from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
import operator

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]
    query: str
    intent: str          # "book" | "movie" | "both"
    context: str         # retrieved docs
    response: str