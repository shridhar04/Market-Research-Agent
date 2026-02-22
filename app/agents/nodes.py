from __future__ import annotations

import json
from typing import Any

from langchain_core.messages import BaseMessage
from langchain_groq import ChatGroq

from app.agents.prompts import (
    COMPETITIVE_PROMPT,
    INSIGHT_PROMPT,
    PLANNER_PROMPT,
    REPORT_PROMPT,
    SENTIMENT_PROMPT,
)
from app.agents.state import ResearchState
from app.agents.tools import competitor_snapshot_tool, market_signal_tool
from app.core.config import settings
from app.services.datacollection import ExternalDataCollector
from app.services.vector_store import ResearchVectorStore


class JsonFallback:
    @staticmethod
    def parse(raw: str, default: dict[str, Any]) -> dict[str, Any]:
        try:
            return json.loads(raw)
        except Exception:
            return default


def _llm() -> ChatGroq:
    return ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=0.2,
        max_tokens=2000,
    )


def _message_to_text(message: BaseMessage | Any) -> str:
    content = getattr(message, "content", None)
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, dict):
                text = item.get("text")
                if text:
                    parts.append(str(text))
            else:
                parts.append(str(item))
        return "\n".join(parts).strip()
    return str(content)


def _invoke_text(prompt: str) -> str:
    return _message_to_text(_llm().invoke(prompt)).strip()


def _react_invoke(prompt: str) -> str:
    try:
        from langgraph.prebuilt import create_react_agent
    except Exception:
        return f"REACT_UNAVAILABLE: {prompt}"

    agent = create_react_agent(model=_llm(), tools=[market_signal_tool, competitor_snapshot_tool])
    response = agent.invoke({"messages": [("user", prompt)]})
    messages = response.get("messages", [])
    if not messages:
        return ""
    return _message_to_text(messages[-1]).strip()


def planner_node(state: ResearchState) -> dict[str, Any]:
    prompt = PLANNER_PROMPT.format(
        objective=state["objective"],
        market=state["market"],
        region=state["region"],
        competitors=", ".join(state["competitors"] or ["N/A"]),
    )

    raw = _invoke_text(prompt)
    plan = JsonFallback.parse(
        raw,
        {
            "hypotheses": ["Price and reliability drive repeat orders"],
            "metrics_to_track": ["repeat_rate", "average_delivery_time", "basket_size"],
            "research_steps": ["collect_reviews", "track_competitor_offers", "synthesize opportunities"],
            "priority_segments": ["young_professionals", "families"],
        },
    )
    return {"research_plan": plan}


def data_collection_node(state: ResearchState) -> dict[str, Any]:
    collector = ExternalDataCollector()
    competitor_notes: list[dict[str, str]] = []

    market_signals = _react_invoke(
        f"Collect market signals for {state['market']} in {state['region']} focused on objective {state['objective']}"
    )

    for competitor in state["competitors"]:
        snapshot = _react_invoke(f"Get a competitive quick-commerce snapshot for {competitor}")
        competitor_notes.append({"competitor": competitor, "snapshot": snapshot})

    feed_urls = [x.strip() for x in settings.news_feeds.split(",") if x.strip()]
    external_news = collector.fetch_rss_articles(feed_urls, max_items=8)
    region_news = collector.collect_quick_commerce_data(state["region"], max_items=8)

    mock_feed: list[str] = []
    if state["include_mock_data"]:
        mock_feed = [
            "Delivery is fast but substitutions are frustrating.",
            "Great discounts, but app sometimes crashes at checkout.",
            "Fresh produce quality improved, very happy with convenience.",
            "Support response is slow when orders are delayed.",
            "Membership free-delivery benefit makes me order more often.",
        ]

    normalized_feedback = collector.normalize_feedback(mock_feed)

    return {
        "collected_data": {
            "market_signals": market_signals,
            "competitor_notes": competitor_notes,
            "customer_feedback": normalized_feedback,
            "news_signals": [
                {"title": a.title, "link": a.link, "source": a.source, "summary": a.summary}
                for a in [*external_news, *region_news][:12]
            ],
            "data_sources": state["data_sources"],
        }
    }


def sentiment_analysis_node(state: ResearchState) -> dict[str, Any]:
    feedback = state["collected_data"].get("customer_feedback", [])
    raw = _invoke_text(SENTIMENT_PROMPT.format(feedback="\n".join(feedback)))
    sentiment = JsonFallback.parse(
        raw,
        {
            "sentiment_breakdown": {"positive": 2, "neutral": 1, "negative": 2},
            "top_complaints": ["substitutions", "support delays", "app stability"],
            "top_love_points": ["fast delivery", "discounts", "convenience"],
            "confidence": 0.62,
        },
    )
    return {"sentiment_analysis": sentiment}


def competitive_intelligence_node(state: ResearchState) -> dict[str, Any]:
    vector_store = ResearchVectorStore()
    news_text = [
        f"{n.get('title', '')}: {n.get('summary', '')}" for n in state["collected_data"].get("news_signals", [])
    ]
    vector_store.index_texts(
        [
            state["collected_data"].get("market_signals", ""),
            *[x.get("snapshot", "") for x in state["collected_data"].get("competitor_notes", [])],
            *news_text,
        ],
        source="market_research",
    )
    retrieved = vector_store.search("pricing strategy retention reliability quick commerce", k=7)

    raw = _invoke_text(COMPETITIVE_PROMPT.format(input_blob=json.dumps({"retrieved": retrieved}, ensure_ascii=True)))
    intel = JsonFallback.parse(
        raw,
        {
            "competitor_moves": ["subscription bundling", "private label push"],
            "strategic_gaps": ["inconsistent substitutions", "weak support turnaround"],
            "opportunity_map": ["improve substitution UX", "launch reliability promise"],
        },
    )
    return {"competitive_intel": intel}


def insight_generation_node(state: ResearchState) -> dict[str, Any]:
    context_blob = {
        "plan": state["research_plan"],
        "sentiment": state["sentiment_analysis"],
        "competitive": state["competitive_intel"],
    }
    raw = _invoke_text(INSIGHT_PROMPT.format(context_blob=json.dumps(context_blob, ensure_ascii=True)))
    insights = JsonFallback.parse(
        raw,
        {
            "executive_summary": "Retention growth is most sensitive to reliability + pricing clarity.",
            "growth_levers": ["delivery reliability tier", "smart bundles", "membership conversion"],
            "risks": ["promotion dependency", "supply volatility"],
            "experiments_next_30_days": ["substitution preference controls", "night delivery campaign"],
            "expected_business_impact": "Higher repeat rate and larger baskets.",
        },
    )
    return {"insights": insights, "summary": insights}


def report_generator_node(state: ResearchState) -> dict[str, Any]:
    input_blob = {
        "objective": state["objective"],
        "market": state["market"],
        "region": state["region"],
        "plan": state["research_plan"],
        "collected": state["collected_data"],
        "sentiment": state["sentiment_analysis"],
        "competitive": state["competitive_intel"],
        "insights": state["insights"],
    }
    markdown = _invoke_text(REPORT_PROMPT.format(input_blob=json.dumps(input_blob, ensure_ascii=True)))
    if not markdown.strip():
        markdown = "# Quick Commerce Research Report\n\nReport generation fallback was used."
    return {"report_markdown": markdown}
