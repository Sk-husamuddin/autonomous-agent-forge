from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from agent.state import AgentState
from agent.nodes.planner import planner_node
from agent.nodes.scraper import scrape_agent
from agent.nodes.analyzer import analyze_agent
from agent.nodes.synthesizer import synthesize_agent
from agent.nodes.writer import report_writer_agent


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("planner_node", planner_node)
    graph.add_node("scrape_agent", scrape_agent)
    graph.add_node("analyze_agent", analyze_agent)
    graph.add_node("synthesize_agent", synthesize_agent)
    graph.add_node("report_writer_agent", report_writer_agent)

    graph.add_edge(START, "planner_node")
    graph.add_edge("planner_node", "scrape_agent")
    graph.add_edge("scrape_agent", "analyze_agent")
    graph.add_edge("analyze_agent", "synthesize_agent")
    graph.add_edge("synthesize_agent", "report_writer_agent")
    graph.add_edge("report_writer_agent", END)

    memory = MemorySaver()
    return graph.compile(checkpointer=memory)


app_graph = build_graph()
