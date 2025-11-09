from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.engine import get_db
from app.models.database import ResearchSession, Report as DBReport, Source as DBSource
from app.models.schemas import ReportRequest, Report
from app.services.llm import ollama_client

router = APIRouter()

@router.post("/generate", response_model=Report)
async def generate_report(
    report_request: ReportRequest,
    db: Session = Depends(get_db)
):
    """Generate a research report"""

    # Verify research session exists
    research_session = db.query(ResearchSession).filter(
        ResearchSession.id == report_request.session_id
    ).first()
    if not research_session:
        raise HTTPException(status_code=404, detail="Research session not found")

    # Get selected sources
    sources = db.query(DBSource).filter(
        DBSource.id.in_(report_request.selected_sources),
        DBSource.session_id == report_request.session_id
    ).all()

    if not sources:
        raise HTTPException(status_code=404, detail="No sources found")

    try:
        # Convert sources to dict format for LLM
        source_dicts = []
        for source in sources:
            source_dict = {
                'title': source.title,
                'abstract': source.abstract,
                'authors': source.authors,
                'publication_date': source.publication_date,
                'journal': source.journal,
                'url': source.url,
                'relevance_analysis': source.relevance_analysis
            }
            source_dicts.append(source_dict)

        # Generate comprehensive report content
        session_data = {
            'topic': research_session.topic,
            'description': research_session.description
        }

        content = ollama_client.generate_full_report(
            source_dicts,
            research_session.topic,
            session_data
        )

        # Create report title
        report_title = f"Research Report: {research_session.topic}"

        # Save report to database
        db_report = DBReport(
            session_id=report_request.session_id,
            title=report_title,
            content=content,
            sources=[{'id': s.id, 'title': s.title, 'url': s.url, 'authors': s.authors, 'journal': s.journal} for s in sources],
            citation_style=report_request.citation_style
        )
        db.add(db_report)
        db.commit()
        db.refresh(db_report)

        return Report.from_orm(db_report)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")

@router.get("/{report_id}", response_model=Report)
async def get_report(
    report_id: int,
    db: Session = Depends(get_db)
):
    """Get a generated report"""

    report = db.query(DBReport).filter(DBReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    return Report.from_orm(report)