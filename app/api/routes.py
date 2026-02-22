from fastapi import APIRouter , Depends
from sqlalchemy.orm import Session

from app.agents.graph import run_market_research
from app.db.repositories import save_research_report
from app.db.session import get_db
from app.schemas import ResearchRequest, ResearchResponse
from app.services.report_storage import S3ReportStorage

router = APIRouter(prefix='/v1/research', tags = ["research"])

@router.post("/analyze",response_model=ResearchResponse)
def analyze_market(payload: ResearchRequest, db: Session = Depends(get_db)):
    result = run_market_research(payload)

    report_markdown = result.get("report_markdown","")
    summary = result.get("summary",{})

    record = save_research_report(
        db,
        objective= payload.objective,
        region=payload.region,
        market=payload.market,
        report_markdown=report_markdown,
        summary_json=summary,
    )

    s3_uri = S3ReportStorage().upload_report(
        record.id,
        {
            "report_id": record.id,
            "objective": payload.objective,
            "market": payload.market,
            "region": payload.region,
            "summary": summary,
            "report_markdown": report_markdown,
            "artifacts": {
                "research_plan": result.get("research_plan", {}),
                "collected_data": result.get("collected_data", {}),
                "sentiment_analysis": result.get("sentiment_analysis", {}),
                "competitive_intel": result.get("competitive_intel", {}),
            },
        },
    )

    return ResearchResponse(
        report_id=record.id,
        summary=summary,
        report_markdown=report_markdown,
        artifacts={
            "research_plan": result.get("research_plan", {}),
            "collected_data": result.get("collected_data", {}),
            "sentiment_analysis": result.get("sentiment_analysis", {}),
            "competitive_intel": result.get("competitive_intel", {}),
            "s3_uri": s3_uri,
        },
    )        