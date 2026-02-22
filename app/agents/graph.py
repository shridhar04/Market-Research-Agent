from langgraph.graph import END, StateGraph

from app.agents.nodes import (
    competitive_intelligence_node,
    data_collection_node,
    insight_generation_node,
    planner_node,
    report_generator_node,
    sentiment_analysis_node,
)
from app.agents.state import ResearchState
from app.schemas import ResearchRequest


def build_graph():
    graph = StateGraph(ResearchState)

    graph.add_node("planner", planner_node)
    graph.add_node("data_collection", data_collection_node)
    graph.add_node("sentiment", sentiment_analysis_node)
    graph.add_node("competitive", competitive_intelligence_node)
    graph.add_node("insights", insight_generation_node)
    graph.add_node("report", report_generator_node)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "data_collection")
    graph.add_edge("data_collection", "sentiment")
    graph.add_edge("sentiment", "competitive")
    graph.add_edge("competitive", "insights")
    graph.add_edge("insights", "report")
    graph.add_edge("report", END)

    return graph.compile()


compiled_graph = build_graph()


def run_market_research(payload: ResearchRequest) -> dict:
    initial_state: ResearchState = {
        "objective": payload.objective,
        "market": payload.market,
        "region": payload.region,
        "competitors": payload.competitors,
        "data_sources": payload.data_sources,
        "include_mock_data": payload.include_mock_data,
        "research_plan": {},
        "collected_data": {},
        "sentiment_analysis": {},
        "competitive_intel": {},
        "insights": {},
        "report_markdown": "",
        "summary": {},
    }
    return compiled_graph.invoke(initial_state)
