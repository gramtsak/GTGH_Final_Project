from langchain_community.tools import WikipediaQueryRun, ArxivQueryRun, DuckDuckGoSearchRun
from langchain_community.utilities import WikipediaAPIWrapper, ArxivAPIWrapper
from langchain_core.tools import tool
from lib.get_llm import get_llm
from langchain_core.prompts import PromptTemplate

llm = get_llm(temp=0)

@tool 
def exists(topic: str, list_of_courses: list) -> tuple:
    """
    Takes list of existing courses and checks if input course is in these.
    Returns:
        (True, corrected_topic)  -> if course DOES exist
        (False, corrected_topic) -> if course does NOT exist
    """
    prompt = PromptTemplate.from_template(
        "You are a spell-checker. "
        "Given an input course name and a list of existing courses, "
        "return the closest matching course name from the list if one exists, "
        "or return the cleaned-up input if no close match is found. "
        "Return ONLY the course name string, nothing else. No JSON, no explanation.\n\n"
        "List of courses: {list_of_courses}\n"
        "Input course: {topic}\n"
        "Closest match or cleaned input:"
    )

    chain = prompt | llm
    response = chain.invoke({
        "list_of_courses": str(list_of_courses),
        "topic": topic
    })

    corrected_topic = response.content.strip().strip('"').strip("'")
    does_exist = corrected_topic in list_of_courses

    return (does_exist, corrected_topic) 


def get_tools():
    """Return the toolset available to the Librarian agent."""
    wiki = WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper())
    arxiv = ArxivQueryRun(api_wrapper=ArxivAPIWrapper())
    ddg = DuckDuckGoSearchRun()
    return [wiki, arxiv, ddg]

def search_combined(query: str) -> str:
    """Helper search: try Wikipedia first, then fall back to DuckDuckGo."""
    wiki = WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper())
    ddg = DuckDuckGoSearchRun()
    try:
        wiki_res = wiki.run(query)
        if "No good Wikipedia Search Result" not in wiki_res:
            return f"Wikipedia: {wiki_res}"
    except Exception:
        pass
    
    try:
        ddg_res = ddg.run(query)
        return f"DuckDuckGo: {ddg_res}"
    except Exception as e:
        return f"Search failed: {str(e)}"