"""
DataChat AI - API Routes and Endpoints
YASH Technologies - Intelligent Data Analytics Platform
"""
import logging
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import JSONResponse

from models.schemas import (
    QueryRequest, QueryResponse, SessionRequest, SessionResponse, 
    MessageResponse, HealthResponse, ErrorResponse, SchemaInfoResponse
)
from services.agent_service import ContextAwareSynapseAgent
from services.session_service import SessionManager
from core.database import SynapseConnectionManager

logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Global instances
agent = None
session_manager = None
db_manager = None


def get_agent() -> ContextAwareSynapseAgent:
    """Dependency to get the AI agent instance."""
    global agent
    if agent is None:
        agent = ContextAwareSynapseAgent()
    return agent


def get_session_manager() -> SessionManager:
    """Dependency to get the session manager instance."""
    global session_manager
    if session_manager is None:
        session_manager = SessionManager()
    return session_manager


def get_db_manager() -> SynapseConnectionManager:
    """Dependency to get the database manager instance."""
    global db_manager
    if db_manager is None:
        db_manager = SynapseConnectionManager()
    return db_manager


@router.post("/query", response_model=QueryResponse)
async def process_query(
    request: QueryRequest,
    agent: ContextAwareSynapseAgent = Depends(get_agent),
    session_manager: SessionManager = Depends(get_session_manager)
):
    """Process a natural language query and return SQL results."""
    try:
        logger.info(f"Processing query: {request.user_question[:100]}...")
        
        # Ensure session exists
        if request.session_id and not session_manager.session_exists(request.session_id):
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check if this is the first message in the session
        is_first_message = False
        if request.session_id:
            messages = session_manager.get_session_history(request.session_id)
            is_first_message = len(messages) == 0
        
        # Process the query
        result = agent.process_query(request.user_question, request.session_id)
        
        # Convert dataframe to list of dictionaries for JSON response
        data = None
        if not result['dataframe'].empty:
            data = result['dataframe'].to_dict('records')
        
        # Save messages to session if session_id provided
        if request.session_id:
            session_manager.save_message(
                request.session_id, 'user', request.user_question
            )
            session_manager.save_message(
                request.session_id, 'bot', result['response'], result.get('sql_query')
            )
            
            # Update session name if this is the first message
            if is_first_message:
                session_manager.update_session_name(request.session_id, request.user_question)
                logger.info(f"Updated session name for first message: {request.user_question[:50]}")
        
        response = QueryResponse(
            success=result['success'],
            user_input=result['user_input'],
            sql_query=result['sql_query'],
            response=result['response'],
            chart_code=result['chart_code'],
            follow_up_questions=result['follow_up_questions'],
            results_count=result['results_count'],
            session_id=result['session_id'],
            best_chart_type=result['best_chart_type'],
            visualization_suggestion=result['visualization_suggestion'],
            data=data
        )
        
        logger.info(f"Query processed successfully. Results: {result['results_count']} rows")
        return response
        
    except Exception as e:
        logger.error(f"Query processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sessions", response_model=SessionResponse)
async def create_session(
    session_manager: SessionManager = Depends(get_session_manager)
):
    """Create a new chat session."""
    try:
        session_id = session_manager.create_session()
        session_info = session_manager.get_session_info(session_id)
        
        if not session_info:
            raise HTTPException(status_code=500, detail="Failed to create session")
        
        return SessionResponse(**session_info)
        
    except Exception as e:
        logger.error(f"Session creation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions", response_model=List[SessionResponse])
async def get_sessions(
    session_manager: SessionManager = Depends(get_session_manager)
):
    """Get all chat sessions."""
    try:
        sessions = session_manager.get_all_sessions()
        return [SessionResponse(**session) for session in sessions]
        
    except Exception as e:
        logger.error(f"Failed to retrieve sessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    session_manager: SessionManager = Depends(get_session_manager)
):
    """Get a specific session."""
    try:
        session_info = session_manager.get_session_info(session_id)
        
        if not session_info:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return SessionResponse(**session_info)
        
    except Exception as e:
        logger.error(f"Failed to retrieve session {session_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: str,
    session_manager: SessionManager = Depends(get_session_manager)
):
    """Delete a chat session."""
    try:
        if not session_manager.session_exists(session_id):
            raise HTTPException(status_code=404, detail="Session not found")
        
        session_manager.delete_session(session_id)
        return {"message": "Session deleted successfully"}
        
    except Exception as e:
        logger.error(f"Failed to delete session {session_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/sessions/{session_id}/name")
async def update_session_name(
    session_id: str,
    request: SessionRequest,
    session_manager: SessionManager = Depends(get_session_manager)
):
    """Update session name."""
    try:
        if not session_manager.session_exists(session_id):
            raise HTTPException(status_code=404, detail="Session not found")
        
        if not request.session_name:
            raise HTTPException(status_code=400, detail="Session name is required")
        
        session_manager.update_session_name(session_id, request.session_name)
        return {"message": "Session name updated successfully"}
        
    except Exception as e:
        logger.error(f"Failed to update session name for {session_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/{session_id}/messages", response_model=List[MessageResponse])
async def get_session_messages(
    session_id: str,
    session_manager: SessionManager = Depends(get_session_manager)
):
    """Get messages for a session."""
    try:
        if not session_manager.session_exists(session_id):
            raise HTTPException(status_code=404, detail="Session not found")
        
        messages = session_manager.get_session_history(session_id)
        return [MessageResponse(**message) for message in messages]
        
    except Exception as e:
        logger.error(f"Failed to retrieve messages for session {session_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/schema", response_model=SchemaInfoResponse)
async def get_schema_info(
    agent: ContextAwareSynapseAgent = Depends(get_agent)
):
    """Get database schema information."""
    try:
        schema_info = agent.get_schema_info()
        tables = ["sales_data", "customer_data", "sapproduct"]  # Known tables
        
        return SchemaInfoResponse(
            tables=tables,
            schema_info=schema_info
        )
        
    except Exception as e:
        logger.error(f"Failed to retrieve schema info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sessions/{session_id}/reset")
async def reset_session_context(
    session_id: str,
    agent: ContextAwareSynapseAgent = Depends(get_agent),
    session_manager: SessionManager = Depends(get_session_manager)
):
    """Reset agent context for a session."""
    try:
        if not session_manager.session_exists(session_id):
            raise HTTPException(status_code=404, detail="Session not found")
        
        agent.reset_context()
        return {"message": "Session context reset successfully"}
        
    except Exception as e:
        logger.error(f"Failed to reset context for session {session_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health", response_model=HealthResponse)
async def health_check(
    db_manager: SynapseConnectionManager = Depends(get_db_manager)
):
    """Health check endpoint with database status."""
    try:
        # Test database connection
        db_status = db_manager.test_connection()
        
        return HealthResponse(
            status="healthy",
            service="DataChat AI Backend",
            company="YASH Technologies",
            database_status=db_status["status"]
        )
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            service="DataChat AI Backend",
            company="YASH Technologies",
            database_status="disconnected"
        )


@router.get("/stats")
async def get_statistics(
    session_manager: SessionManager = Depends(get_session_manager)
):
    """Get application statistics."""
    try:
        stats = session_manager.get_session_statistics()
        return {
            "service": "DataChat AI Backend",
            "company": "YASH Technologies",
            "statistics": stats
        }
        
    except Exception as e:
        logger.error(f"Failed to retrieve statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cleanup")
async def cleanup_old_sessions(
    days_old: int = 30,
    session_manager: SessionManager = Depends(get_session_manager)
):
    """Clean up old sessions."""
    try:
        deleted_count = session_manager.cleanup_old_sessions(days_old)
        return {
            "message": f"Cleaned up {deleted_count} old sessions",
            "days_old": days_old
        }
        
    except Exception as e:
        logger.error(f"Failed to cleanup sessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/test-connection")
async def test_database_connection(
    db_manager: SynapseConnectionManager = Depends(get_db_manager)
):
    """Test database connection."""
    try:
        result = db_manager.test_connection()
        return result
        
    except Exception as e:
        logger.error(f"Database connection test failed: {e}")
        return {
            "status": "error",
            "message": str(e),
            "test_result": None
        }
