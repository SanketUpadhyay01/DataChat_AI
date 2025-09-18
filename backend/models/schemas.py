"""
DataChat AI - Pydantic Models and Schemas
YASH Technologies - Intelligent Data Analytics Platform
"""
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class QueryRequest(BaseModel):
    """Request model for query processing."""
    user_question: str = Field(..., description="User's natural language question")
    session_id: Optional[str] = Field(None, description="Session ID for context")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_question": "Show me today's sales data",
                "session_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }


class QueryResponse(BaseModel):
    """Response model for query processing."""
    success: bool = Field(..., description="Whether the query was successful")
    user_input: str = Field(..., description="Original user input")
    sql_query: str = Field(..., description="Generated SQL query")
    response: str = Field(..., description="AI assistant response")
    chart_code: str = Field("", description="Generated chart code")
    follow_up_questions: List[str] = Field(default_factory=list, description="Follow-up questions")
    results_count: int = Field(0, description="Number of results returned")
    session_id: str = Field(..., description="Session ID")
    best_chart_type: str = Field("", description="Recommended chart type")
    visualization_suggestion: str = Field("", description="Visualization suggestion")
    data: Optional[List[Dict[str, Any]]] = Field(None, description="Query results data")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "user_input": "Show me today's sales data",
                "sql_query": "SELECT * FROM dbo.sales_data WHERE CAST(order_date AS DATE) = CAST(GETDATE() AS DATE)",
                "response": "Here are today's sales results...",
                "chart_code": "",
                "follow_up_questions": ["Would you like to see a chart?", "What about yesterday's data?"],
                "results_count": 25,
                "session_id": "550e8400-e29b-41d4-a716-446655440000",
                "best_chart_type": "BAR CHART",
                "visualization_suggestion": "Would you like to see a bar chart?",
                "data": [{"column1": "value1", "column2": "value2"}]
            }
        }


class SessionRequest(BaseModel):
    """Request model for session operations."""
    session_id: Optional[str] = Field(None, description="Session ID")
    session_name: Optional[str] = Field(None, description="Session name")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "550e8400-e29b-41d4-a716-446655440000",
                "session_name": "Sales Analysis Chat"
            }
        }


class SessionResponse(BaseModel):
    """Response model for session operations."""
    session_id: str = Field(..., description="Session ID")
    name: str = Field(..., description="Session name")
    created_at: str = Field(..., description="Creation timestamp")
    last_activity: str = Field(..., description="Last activity timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "550e8400-e29b-41d4-a716-446655440000",
                "name": "Sales Analysis Chat",
                "created_at": "2024-01-15T10:30:00",
                "last_activity": "2024-01-15T11:45:00"
            }
        }


class MessageResponse(BaseModel):
    """Response model for session messages."""
    type: str = Field(..., description="Message type (user/bot)")
    content: str = Field(..., description="Message content")
    sql_query: Optional[str] = Field(None, description="SQL query if applicable")
    timestamp: str = Field(..., description="Message timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "type": "user",
                "content": "Show me today's sales",
                "sql_query": None,
                "timestamp": "2024-01-15T10:30:00"
            }
        }


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str = Field(..., description="Service status")
    service: str = Field(..., description="Service name")
    company: str = Field(..., description="Company name")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")
    database_status: str = Field("unknown", description="Database connection status")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "service": "DataChat AI Backend",
                "company": "YASH Technologies",
                "timestamp": "2024-01-15T10:30:00Z",
                "database_status": "connected"
            }
        }


class ErrorResponse(BaseModel):
    """Response model for errors."""
    success: bool = Field(False, description="Always false for errors")
    error: str = Field(..., description="Error message")
    error_type: str = Field(..., description="Error type")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error": "Database connection failed",
                "error_type": "DatabaseError",
                "timestamp": "2024-01-15T10:30:00Z"
            }
        }


class DataExportRequest(BaseModel):
    """Request model for data export."""
    session_id: str = Field(..., description="Session ID")
    format: str = Field("csv", description="Export format (csv, json, excel)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "550e8400-e29b-41d4-a716-446655440000",
                "format": "csv"
            }
        }


class SchemaInfoResponse(BaseModel):
    """Response model for database schema information."""
    tables: List[str] = Field(..., description="Available table names")
    schema_info: str = Field(..., description="Detailed schema information")
    
    class Config:
        json_schema_extra = {
            "example": {
                "tables": ["sales_data", "customer_data", "sapproduct"],
                "schema_info": "Table: sales_data\n  - order_id (varchar)\n  - customer_id (varchar)..."
            }
        }