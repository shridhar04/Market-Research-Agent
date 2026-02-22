from sqlalchemy.orm import Session

from app.db.models import ResearchReport

def save_research_report(
        db:Session,
        *,
        objective:str,
        region:str,
        market:str,
        report_markdown:str,
        summary_json:dict, 
        )->ResearchReport:
    record = ResearchReport(
        objective=objective,
        region=region,
        market=market,
        report_markdown=report_markdown,
        summary_json=summary_json,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record