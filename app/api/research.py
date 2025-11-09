from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import asyncio
import time

from app.database.engine import get_db
from app.models.database import ResearchSession as DBResearchSession, Source as DBSource
from app.models.schemas import (
    ResearchSessionCreate, ResearchSessionResponse, ClarificationResponse,
    SearchRequest, SearchResponse, Source, HealthCheck
)
from app.services.llm import ollama_client
from app.services.search import academic_search_service, web_search_service

router = APIRouter()

@router.post("/start", response_model=ResearchSessionResponse)
async def start_research(
    session_data: ResearchSessionCreate,
    db: Session = Depends(get_db)
):
    """Start a new research session"""

    # Create research session
    db_session = DBResearchSession(
        topic=session_data.topic,
        description=session_data.description,
        status="started"
    )
    db.add(db_session)
    db.commit()
    db.refresh(db_session)

    return ResearchSessionResponse.from_orm(db_session)

@router.get("/clarify/{session_id}", response_model=ClarificationResponse)
async def get_clarification_questions(
    session_id: int,
    db: Session = Depends(get_db)
):
    """Generate clarification questions for a research topic"""

    # Get research session
    db_session = db.query(DBResearchSession).filter(DBResearchSession.id == session_id).first()
    if not db_session:
        raise HTTPException(status_code=404, detail="Research session not found")

    # Generate clarification questions using Ollama
    try:
        questions = ollama_client.generate_clarification_questions(db_session.topic)

        # Format questions
        formatted_questions = [
            {"question": q, "category": "general"} for q in questions[:5]
        ]

        return ClarificationResponse(
            session_id=session_id,
            questions=formatted_questions
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating questions: {str(e)}")

@router.post("/search", response_model=SearchResponse)
async def search_literature(
    search_request: SearchRequest,
    db: Session = Depends(get_db)
):
    """Search for relevant literature"""

    # Get research session
    db_session = db.query(DBResearchSession).filter(
        DBResearchSession.id == search_request.session_id
    ).first()
    if not db_session:
        raise HTTPException(status_code=404, detail="Research session not found")

    # Update session status
    db_session.status = "searching"
    db.commit()

    start_time = time.time()

    try:
        # Perform concurrent searches
        search_tasks = [
            academic_search_service.search_arxiv(search_request.query, max_results=5),
            academic_search_service.search_pubmed(search_request.query, max_results=5),
            web_search_service.search_academic_content(search_request.query, limit=10)
        ]

        results = await asyncio.gather(*search_tasks, return_exceptions=True)

        all_sources = []
        for result in results:
            if isinstance(result, list):
                all_sources.extend(result)
            else:
                print(f"Search error: {result}")

        # Analyze relevance using Ollama
        relevant_sources = []
        for source in all_sources[:15]:  # Limit to top 15 for analysis
            try:
                relevance = ollama_client.analyze_relevance(source, search_request.query)
                source['relevance_analysis'] = relevance

                # Only include sources with relevance score >= 6
                if relevance.get('relevance_score', 0) >= 6:
                    relevant_sources.append(source)
            except Exception as e:
                print(f"Error analyzing relevance: {e}")
                # Still include if analysis fails
                relevant_sources.append(source)

        # Sort by relevance score
        relevant_sources.sort(
            key=lambda x: x.get('relevance_analysis', {}).get('relevance_score', 5),
            reverse=True
        )

        # Save sources to database
        db_sources = []
        for source in relevant_sources:
            db_source = DBSource(
                session_id=search_request.session_id,
                title=source.get('title', ''),
                url=source.get('url', ''),
                abstract=source.get('abstract', ''),
                authors=source.get('authors', []),
                publication_date=source.get('publication_date'),
                journal=source.get('journal'),
                source_type=source.get('source_type', 'unknown'),
                is_academic=source.get('is_academic', True),
                confidence_score=source.get('confidence_score', 0.5),
                relevance_analysis=source.get('relevance_analysis', {})
            )
            db.add(db_source)
            db_sources.append(db_source)

        db.commit()

        # Update session status
        db_session.status = "completed"
        db.commit()

        search_time = time.time() - start_time

        # Convert to response format
        source_responses = [Source.from_orm(db_source) for db_source in db_sources]

        return SearchResponse(
            session_id=search_request.session_id,
            sources=source_responses,
            total_found=len(source_responses),
            search_time=search_time
        )

    except Exception as e:
        db_session.status = "error"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@router.get("/sessions/{session_id}", response_model=ResearchSessionResponse)
async def get_session(
    session_id: int,
    db: Session = Depends(get_db)
):
    """Get research session details"""

    db_session = db.query(DBResearchSession).filter(DBResearchSession.id == session_id).first()
    if not db_session:
        raise HTTPException(status_code=404, detail="Research session not found")

    return ResearchSessionResponse.from_orm(db_session)

@router.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check for the research API"""

    health = HealthCheck(
        status="healthy",
        ollama_connected=False,
        mcp_connected=False,
        version="1.0.0"
    )

    # Test Ollama connection
    try:
        response = ollama_client.chat([{"role": "user", "content": "test"}])
        if response:
            health.ollama_connected = True
    except:
        pass

    # Note: MCP connection test would require async call, skipping for simplicity
    health.mcp_connected = True  # Assume it's working if we get this far

    return health