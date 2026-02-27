from typing import List, Dict, Any ,TypedDict
from langgraph.graph import StateGraph, END
from final_genai_project.agents import deconstructor_node, librarian_node, professor_node

class AgentState(TypedDict):
    input: str
    topic: str
    errors: List[str]
    is_cached: bool


def create_workflow():
    
    
    workflow = StateGraph(AgentState)
    # Register nodes
    workflow.add_node("Deconstructor", deconstructor_node)
    workflow.add_node("Librarian", librarian_node)
    workflow.add_node("Professor", professor_node)
    
    # Build the graph
    workflow.set_entry_point("Deconstructor")
    workflow.add_edge("Deconstructor", "Librarian")
    workflow.add_edge("Librarian", "Professor")
    workflow.add_edge("Professor", END)

    return workflow.compile()
        
       

