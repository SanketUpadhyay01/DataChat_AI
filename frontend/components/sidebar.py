"""
DataChat AI - Sidebar Interface Components
YASH Technologies - Intelligent Data Analytics Platform
"""
import pandas as pd
import streamlit as st
import logging
import base64
import os

logger = logging.getLogger(__name__)


def load_logo_base64(image_path):
    """Load and encode logo image to base64."""
    try:
        if os.path.exists(image_path):
            with open(image_path, "rb") as image_file:
                encoded = base64.b64encode(image_file.read()).decode()
                logger.info(f"Logo loaded successfully from {image_path}")
                return f"data:image/png;base64,{encoded}"
        else:
            logger.warning(f"Logo file not found at {image_path}")
            return None
    except Exception as e:
        logger.error(f"Error loading logo: {e}")
        return None


def sidebar_interface():
    """Sidebar with session management and logo."""
    with st.sidebar:
        # Display YASH Technologies logo
        logo_path = "D:/coca-new/frontend/components/logo.png" 
        logo_base64 = load_logo_base64(logo_path)

        if logo_base64:
            st.markdown(f"""
            <div class="sidebar-logo">
                <img src="{logo_base64}" alt="YASH Technologies">
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="sidebar-logo">
                <div class="sidebar-logo-text">YASH Technologies</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("### Chat Sessions")

        # New chat button
        col1, col2 = st.columns([2, 1])
        with col1:
            if st.button("➕ New Chat", width='stretch'):
                logger.info("User action: Started new chat session")
                # Create new session via API
                try:
                    session_response = st.session_state.api_client.create_session()
                    if session_response:
                        st.session_state.current_session_id = session_response['session_id']
                        st.session_state.chat_history = []
                        st.session_state.show_welcome = True
                        st.session_state.current_followup_questions = []
                        st.session_state.first_message_sent = False
                        logger.info(f"Created new session: {st.session_state.current_session_id}")
                        st.rerun()
                except Exception as e:
                    logger.error(f"Failed to create new session: {e}")
                    st.error("Failed to create new session")

        with col2:
            if st.button("🗑️", key="delete_current", help="Delete current session"):
                if st.session_state.current_session_id:
                    try:
                        st.session_state.api_client.delete_session(st.session_state.current_session_id)
                        logger.info(f"User action: Deleted session {st.session_state.current_session_id}")
                        st.session_state.current_session_id = None
                        st.session_state.chat_history = []
                        st.session_state.show_welcome = True
                        st.session_state.current_followup_questions = []
                        st.session_state.first_message_sent = False
                        st.rerun()
                    except Exception as e:
                        logger.error(f"Failed to delete session: {e}")
                        st.error("Failed to delete session")

        st.divider()

        # Display sessions
        try:
            # Get fresh sessions list (not cached) to see updated names
            sessions = st.session_state.api_client.get_sessions()
            
            if sessions:
                st.markdown("#### Recent Conversations")
                for session in sessions[:10]:
                    session_name = session['name']
                    session_id = session['session_id']

                    col1, col2 = st.columns([4, 1])

                    with col1:
                        is_active = session_id == st.session_state.current_session_id
                        button_label = f"{'✓ ' if is_active else ''}{session_name}"

                        if st.button(button_label, key=f"session_{session_id}", width='stretch'):
                            logger.info(f"User action: Switched to session {session_id} - {session_name}")
                            st.session_state.current_session_id = session_id
                            
                            # Load session history
                            try:
                                messages = st.session_state.api_client.get_session_messages(session_id)
                                st.session_state.chat_history = []
                                
                                # Convert API messages to frontend format
                                for msg in messages:
                                    if msg['type'] == 'user':
                                        st.session_state.chat_history.append({
                                            'type': 'user',
                                            'content': msg['content'],
                                            'timestamp': msg['timestamp']
                                        })
                                    else:
                                        st.session_state.chat_history.append({
                                            'type': 'bot',
                                            'content': msg['content'],
                                            'response': msg['content'],
                                            'sql_query': msg.get('sql_query', ''),
                                            'dataframe': pd.DataFrame(),  # Can't restore dataframe from history
                                            'chart_code': '',  # Can't restore chart code from history
                                            'follow_up_questions': [],
                                            'timestamp': msg['timestamp']
                                        })
                                
                                st.session_state.show_welcome = len(messages) == 0
                                st.session_state.current_followup_questions = []
                                st.session_state.first_message_sent = len(messages) > 0
                                
                            except Exception as e:
                                logger.error(f"Failed to load session history: {e}")
                                st.session_state.chat_history = []
                                st.session_state.show_welcome = True
                            
                            st.rerun()

                    with col2:
                        if st.button("🗑️", key=f"delete_{session_id}", help=f"Delete {session_name}"):
                            try:
                                st.session_state.api_client.delete_session(session_id)
                                logger.info(f"User action: Deleted session {session_id} - {session_name}")
                                if session_id == st.session_state.current_session_id:
                                    st.session_state.current_session_id = None
                                    st.session_state.chat_history = []
                                    st.session_state.show_welcome = True
                                    st.session_state.current_followup_questions = []
                                    st.session_state.first_message_sent = False
                                st.rerun()
                            except Exception as e:
                                logger.error(f"Failed to delete session: {e}")
                                st.error("Failed to delete session")
            else:
                st.info("No chat sessions yet. Start a new conversation!")
        
        except Exception as e:
            logger.error(f"Failed to load sessions: {e}")
            st.error("Failed to load sessions")

        st.divider()

        # Database connection status
        try:
            health_response = st.session_state.api_client.health_check()
            if health_response and health_response.get('database_status') == 'connected':
                st.success("🟢 Database Connected")
                st.caption("Ready to query your data")
            else:
                st.error("🔴 Database Connection Error")
                st.caption("Check backend service")
        except Exception as e:
            st.error("🔴 Backend Service Error")
            st.caption(f"Error: {str(e)[:50]}...")
            logger.error(f"Health check error in sidebar: {e}")

        # API endpoint info (for debugging)
        if st.checkbox("Show API Info", value=False):
            st.caption(f"Backend: {st.session_state.api_client.base_url}")
            st.caption(f"Status: {st.session_state.backend_status}")