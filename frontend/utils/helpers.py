"""
DataChat AI - Frontend Helper Functions and API Client
YASH Technologies - Intelligent Data Analytics Platform
"""
import requests
import logging
from typing import Dict, List, Optional, Any
import streamlit as st

logger = logging.getLogger(__name__)


class APIClient:
    """Client for communicating with the DataChat AI backend API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.api_base = f"{base_url}/api/v1"
        self.timeout = 30
        
    def _make_request(self, method: str, endpoint: str, data: Dict = None, params: Dict = None) -> Optional[Dict]:
        """Make HTTP request to the backend API."""
        url = f"{self.api_base}{endpoint}"
        
        try:
            if method.upper() == "GET":
                response = requests.get(url, params=params, timeout=self.timeout)
            elif method.upper() == "POST":
                response = requests.post(url, json=data, timeout=self.timeout)
            elif method.upper() == "PUT":
                response = requests.put(url, json=data, timeout=self.timeout)
            elif method.upper() == "DELETE":
                response = requests.delete(url, timeout=self.timeout)
            else:
                logger.error(f"Unsupported HTTP method: {method}")
                return None
                
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.ConnectionError:
            logger.error(f"Connection error to {url}")
            st.error("⚠️ Cannot connect to backend service. Please ensure the FastAPI backend is running.")
            return None
        except requests.exceptions.Timeout:
            logger.error(f"Request timeout to {url}")
            st.error("⏱️ Request timed out. Please try again.")
            return None
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error {e.response.status_code} for {url}: {e}")
            if e.response.status_code == 404:
                st.error("❌ Resource not found.")
            elif e.response.status_code == 500:
                st.error("🔧 Backend service error. Please contact support.")
            else:
                st.error(f"❌ Request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error for {url}: {e}")
            st.error(f"💥 Unexpected error: {str(e)}")
            return None
    
    def health_check(self) -> Optional[Dict]:
        """Check backend service health."""
        return self._make_request("GET", "/health")
    
    def process_query(self, user_question: str, session_id: str = None) -> Optional[Dict]:
        """Process a natural language query."""
        data = {
            "user_question": user_question,
            "session_id": session_id
        }
        return self._make_request("POST", "/query", data=data)
    
    def create_session(self) -> Optional[Dict]:
        """Create a new chat session."""
        return self._make_request("POST", "/sessions")
    
    def get_sessions(self) -> List[Dict]:
        """Get all chat sessions."""
        result = self._make_request("GET", "/sessions")
        return result if result else []
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get a specific session."""
        return self._make_request("GET", f"/sessions/{session_id}")
    
    def delete_session(self, session_id: str) -> Optional[Dict]:
        """Delete a chat session."""
        return self._make_request("DELETE", f"/sessions/{session_id}")
    
    def update_session_name(self, session_id: str, session_name: str) -> Optional[Dict]:
        """Update session name."""
        data = {"session_name": session_name}
        return self._make_request("PUT", f"/sessions/{session_id}/name", data=data)
    
    def get_session_messages(self, session_id: str) -> List[Dict]:
        """Get messages for a session."""
        result = self._make_request("GET", f"/sessions/{session_id}/messages")
        return result if result else []
    
    def get_schema_info(self) -> Optional[Dict]:
        """Get database schema information."""
        return self._make_request("GET", "/schema")
    
    def reset_session_context(self, session_id: str) -> Optional[Dict]:
        """Reset agent context for a session."""
        return self._make_request("POST", f"/sessions/{session_id}/reset")
    
    def get_statistics(self) -> Optional[Dict]:
        """Get application statistics."""
        return self._make_request("GET", "/stats")
    
    def cleanup_old_sessions(self, days_old: int = 30) -> Optional[Dict]:
        """Clean up old sessions."""
        params = {"days_old": days_old}
        return self._make_request("POST", "/cleanup", params=params)
    
    def test_database_connection(self) -> Optional[Dict]:
        """Test database connection."""
        return self._make_request("GET", "/test-connection")


def format_timestamp(timestamp: str) -> str:
    """Format timestamp for display."""
    try:
        from datetime import datetime
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        return dt.strftime("%m/%d %H:%M")
    except Exception:
        return timestamp


def truncate_text(text: str, max_length: int = 50) -> str:
    """Truncate text to specified length."""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def validate_session_id(session_id: str) -> bool:
    """Validate session ID format."""
    if not session_id:
        return False
    
    # Basic UUID format validation
    import re
    uuid_pattern = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', re.IGNORECASE)
    return bool(uuid_pattern.match(session_id))


def format_sql_query(sql: str) -> str:
    """Format SQL query for display."""
    if not sql:
        return ""
    
    # Basic SQL formatting
    keywords = ['SELECT', 'FROM', 'WHERE', 'JOIN', 'LEFT JOIN', 'RIGHT JOIN', 
                'INNER JOIN', 'GROUP BY', 'ORDER BY', 'HAVING', 'UNION', 'INSERT', 
                'UPDATE', 'DELETE', 'CREATE', 'ALTER', 'DROP']
    
    formatted_sql = sql
    for keyword in keywords:
        formatted_sql = formatted_sql.replace(keyword, f'\n{keyword}')
        formatted_sql = formatted_sql.replace(keyword.lower(), f'\n{keyword}')
    
    # Clean up extra newlines
    lines = [line.strip() for line in formatted_sql.split('\n') if line.strip()]
    return '\n'.join(lines)


def format_number(num: float, decimals: int = 2) -> str:
    """Format number with commas and specified decimals."""
    try:
        if num >= 1000000:
            return f"{num/1000000:.1f}M"
        elif num >= 1000:
            return f"{num/1000:.1f}K"
        else:
            return f"{num:,.{decimals}f}"
    except (TypeError, ValueError):
        return str(num)


def create_download_link(data: str, filename: str, link_text: str) -> str:
    """Create download link for data."""
    import base64
    
    b64 = base64.b64encode(data.encode()).decode()
    return f'<a href="data:file/txt;base64,{b64}" download="{filename}">{link_text}</a>'


def log_user_action(action: str, details: str = ""):
    """Log user actions for analytics."""
    logger.info(f"User action: {action} - {details}")


def handle_api_error(error: Exception, context: str = ""):
    """Handle API errors gracefully."""
    error_msg = str(error)
    
    if "Connection" in error_msg:
        st.error("🔌 Connection error. Please check if the backend service is running.")
    elif "Timeout" in error_msg:
        st.error("⏱️ Request timed out. Please try again.")
    elif "404" in error_msg:
        st.error("🔍 Resource not found.")
    elif "500" in error_msg:
        st.error("🔧 Server error. Please contact support.")
    else:
        st.error(f"❌ Error: {error_msg}")
    
    logger.error(f"API error in {context}: {error}")


def check_backend_availability(api_client: APIClient) -> bool:
    """Check if backend is available."""
    try:
        health = api_client.health_check()
        return health is not None and health.get('status') == 'healthy'
    except Exception:
        return False


def format_dataframe_for_display(df, max_rows: int = 20):
    """Format dataframe for display in Streamlit."""
    if df.empty:
        return df
    
    # Limit rows for display
    display_df = df.head(max_rows) if len(df) > max_rows else df
    
    # Format numeric columns
    for col in display_df.columns:
        if display_df[col].dtype in ['float64', 'float32']:
            display_df[col] = display_df[col].round(2)
    
    return display_df


def get_chart_recommendations(df) -> List[str]:
    """Get chart type recommendations based on dataframe."""
    recommendations = []
    
    if df.empty:
        return recommendations
    
    numeric_cols = df.select_dtypes(include=['number']).columns
    categorical_cols = df.select_dtypes(include=['object', 'string']).columns
    
    if len(categorical_cols) >= 1 and len(numeric_cols) >= 1:
        recommendations.append("Bar Chart - Compare values across categories")
        
    if len(categorical_cols) == 1 and len(df[categorical_cols[0]].unique()) <= 8:
        recommendations.append("Pie Chart - Show distribution of categories")
        
    if any('date' in col.lower() or 'time' in col.lower() for col in df.columns):
        recommendations.append("Line Chart - Show trends over time")
        
    if len(numeric_cols) >= 1:
        recommendations.append("Histogram - Show distribution of values")
        
    if len(categorical_cols) >= 1 and len(numeric_cols) >= 1:
        recommendations.append("Box Plot - Compare distributions across groups")
    
    return recommendations[:3]  # Return top 3 recommendations


# Cache frequently used functions
@st.cache_data(ttl=300)  # Cache for 5 minutes
def cached_health_check(api_client: APIClient):
    """Cached health check to avoid frequent API calls."""
    return api_client.health_check()