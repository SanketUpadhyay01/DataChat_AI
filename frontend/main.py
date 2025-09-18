"""
DataChat AI - Streamlit Frontend Main Application
YASH Technologies - Intelligent Data Analytics Platform
"""
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import requests
import logging
from datetime import datetime
from typing import Dict, Any, List

from components.styling import load_professional_css
from components.sidebar import sidebar_interface
from components.chat import (
    display_header, display_welcome_message, display_chat_message,
    display_followup_questions
)
from utils.helpers import APIClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="DataChat AI - YASH Technologies",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


def init_session_state():
    """Initialize Streamlit session state."""
    logger.info("Initializing session state")

    if 'api_client' not in st.session_state:
        st.session_state.api_client = APIClient()

    if 'current_session_id' not in st.session_state:
        st.session_state.current_session_id = None

    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []

    if 'show_welcome' not in st.session_state:
        st.session_state.show_welcome = True

    if 'current_followup_questions' not in st.session_state:
        st.session_state.current_followup_questions = []

    if 'first_message_sent' not in st.session_state:
        st.session_state.first_message_sent = False

    if 'backend_status' not in st.session_state:
        st.session_state.backend_status = "checking"


def check_backend_status():
    """Check if backend is running and update status."""
    try:
        health_response = st.session_state.api_client.health_check()
        if health_response and health_response.get('status') == 'healthy':
            st.session_state.backend_status = "connected"
            return True
        else:
            st.session_state.backend_status = "disconnected"
            return False
    except Exception as e:
        logger.error(f"Backend health check failed: {e}")
        st.session_state.backend_status = "disconnected"
        return False


def process_user_input(user_input: str):
    """Process user input and update chat history."""
    logger.info(f"User action: Submitted query - {user_input[:100]}...")

    # Hide welcome message after first input
    st.session_state.show_welcome = False

    # Check if this is the first message in the session
    is_first_message = not st.session_state.first_message_sent

    # Add user message to chat
    user_message = {
        'type': 'user',
        'content': user_input,
        'timestamp': datetime.now().isoformat()
    }
    st.session_state.chat_history.append(user_message)

    # Create session if needed
    if not st.session_state.current_session_id:
        try:
            session_response = st.session_state.api_client.create_session()
            if session_response:
                st.session_state.current_session_id = session_response['session_id']
                logger.info(f"Created new session: {st.session_state.current_session_id}")
        except Exception as e:
            logger.error(f"Failed to create session: {e}")
            st.error("Failed to create session. Please try again.")
            return

    # Process query with backend API
    with st.spinner("🔍 DataBot is analyzing your query..."):
        try:
            query_response = st.session_state.api_client.process_query(
                user_input, st.session_state.current_session_id
            )

            if query_response and query_response.get('success'):
                # Update session name if this is the first message
                if is_first_message:
                    try:
                        st.session_state.api_client.update_session_name(
                            st.session_state.current_session_id, user_input
                        )
                        logger.info(f"Session name updated for first message: {user_input[:50]}")
                    except Exception as e:
                        logger.error(f"Failed to update session name: {e}")

                # Store bot response with all data
                bot_message = {
                    'type': 'bot',
                    'content': query_response['response'],
                    'response': query_response['response'],
                    'sql_query': query_response.get('sql_query', ''),
                    'dataframe': pd.DataFrame(query_response.get('data', [])) if query_response.get('data') else pd.DataFrame(),
                    'chart_code': query_response.get('chart_code', ''),
                    'follow_up_questions': query_response.get('follow_up_questions', []),
                    'timestamp': datetime.now().isoformat()
                }

                st.session_state.chat_history.append(bot_message)
                st.session_state.first_message_sent = True

                logger.info(f"Query processed successfully. Results: {query_response.get('results_count', 0)} rows")

            else:
                error_message = query_response.get('error', 'Unknown error occurred') if query_response else 'No response from server'
                st.error(f"Query processing failed: {error_message}")
                
                # Add error message to chat
                error_bot_message = {
                    'type': 'bot',
                    'content': f"I apologize, but I encountered an error: {error_message}",
                    'response': f"I apologize, but I encountered an error: {error_message}",
                    'sql_query': '',
                    'dataframe': pd.DataFrame(),
                    'chart_code': '',
                    'follow_up_questions': [],
                    'timestamp': datetime.now().isoformat()
                }
                st.session_state.chat_history.append(error_bot_message)

        except Exception as e:
            logger.error(f"API call failed: {e}")
            st.error(f"Failed to process query: {str(e)}")
            
            # Add error message to chat
            error_bot_message = {
                'type': 'bot',
                'content': "I apologize, but I'm having trouble connecting to the backend service. Please try again.",
                'response': "I apologize, but I'm having trouble connecting to the backend service. Please try again.",
                'sql_query': '',
                'dataframe': pd.DataFrame(),
                'chart_code': '',
                'follow_up_questions': [],
                'timestamp': datetime.now().isoformat()
            }
            st.session_state.chat_history.append(error_bot_message)


def main_chat_interface():
    """Main chat interface."""
    # Check backend status
    if st.session_state.backend_status == "checking":
        check_backend_status()

    # Display backend status warning if disconnected
    if st.session_state.backend_status == "disconnected":
        st.error("⚠️ Backend service is not available. Please ensure the FastAPI backend is running on port 8000.")
        if st.button("🔄 Retry Connection"):
            check_backend_status()
            st.rerun()
        return

    # Display header
    display_header()

    # Show welcome message if it's a new chat
    if st.session_state.show_welcome and not st.session_state.chat_history:
        display_welcome_message()

    # Chat container
    chat_container = st.container()

    with chat_container:
        # Display chat history
        for i, message in enumerate(st.session_state.chat_history):
            if message['type'] == 'user':
                display_chat_message(message['content'], is_user=True, message_index=i)
            else:
                display_chat_message(message, is_user=False, message_index=i)

    # Display current follow-up questions
    if st.session_state.current_followup_questions:
        display_followup_questions(st.session_state.current_followup_questions)

    # Input area
    st.markdown("---")

    user_input = st.chat_input("💬 Ask DataBot about your Azure Synapse data...", key="main_input")

    if user_input:
        # Clear follow-up questions when new input is entered
        st.session_state.current_followup_questions = []
        process_user_input(user_input)
        st.rerun()


def main():
    """Main application entry point."""
    try:
        logger.info("Starting DataChat AI frontend application")

        # Load CSS
        load_professional_css()

        # Initialize session state
        init_session_state()

        # Sidebar
        sidebar_interface()

        # Main chat interface
        main_chat_interface()

        # Footer
        st.markdown("---")
        st.markdown("""
        <div style="text-align: center; color: #666; font-size: 0.85rem;">
            <p>Powered by YASH Technologies | DataChat AI v2.1 | Enterprise Analytics Solution</p>
        </div>
        """, unsafe_allow_html=True)

        logger.info("DataChat AI frontend application loaded successfully")

    except Exception as e:
        logger.error(f"Main application error: {e}", exc_info=True)
        st.error(f"Application error: {e}")
        st.info("Please refresh the page or contact support if the issue persists.")


if __name__ == "__main__":
    # Run the application
    main()