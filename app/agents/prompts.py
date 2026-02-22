PLANNER_PROMPT = """
You are a Planner Agent for Quick Commerce market research.
Create a concise JSON plan with fields:
- hypotheses: list[str]
- metrics_to_track: list[str]
- research_steps: list[str]
- priority_segments: list[str]
Objective: {objective}
Market: {market}
Region: {region}
Competitors: {competitors}
"""

SENTIMENT_PROMPT = """
You are a Sentiment Analysis Agent.
Given customer feedback texts, return JSON with:
- sentiment_breakdown: {{positive: int, neutral: int, negative: int}}
- top_complaints: list[str]
- top_love_points: list[str]
- confidence: float (0 to 1)
Feedback:
{feedback}
"""

COMPETITIVE_PROMPT = """
You are a Competitive Intelligence Agent.
Use available findings to produce JSON with:
- competitor_moves: list[str]
- strategic_gaps: list[str]
- opportunity_map: list[str]
Input:
{input_blob}
"""

INSIGHT_PROMPT = """
You are an Insight Generation Agent.
Synthesize all prior analyses and return JSON with:
- executive_summary: str
- growth_levers: list[str]
- risks: list[str]
- experiments_next_30_days: list[str]
- expected_business_impact: str
Context:
{context_blob}
"""

REPORT_PROMPT = """
You are a Report Generator Agent.
Generate a markdown report with sections:
1) Objective
2) Market Snapshot
3) Sentiment Findings
4) Competitive Intelligence
5) Prioritized Recommendations
6) 30-Day Action Plan with owner suggestions
7) KPIs to measure

Use concise business language.
Inputs:
{input_blob}
"""
