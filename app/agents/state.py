from typing import Any, TypedDict


class ResearchState(TypedDict):
    objective: str
    market: str
    region: str
    competitors: list[str]
    data_sources: list[str]
    include_mock_data: bool

    research_plan: dict[str, Any]
    collected_data: dict[str, Any]
    sentiment_analysis: dict[str, Any]
    competitive_intel: dict[str, Any]
    insights: dict[str, Any]
    report_markdown: str
    summary: dict[str, Any]