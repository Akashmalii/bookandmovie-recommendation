from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.nodes import intent_router, retriever, llm_generator

def build_graph():
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("router",    intent_router)
    graph.add_node("retriever", retriever)
    graph.add_node("generator", llm_generator)
    
    # Define edges
    graph.set_entry_point("router")
    graph.add_edge("router",    "retriever")
    graph.add_edge("retriever", "generator")
    graph.add_edge("generator", END)
    
    return graph.compile()

chatbot = build_graph()