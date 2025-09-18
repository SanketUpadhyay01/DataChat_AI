"""
DataChat AI - Chat Interface Components
YASH Technologies - Intelligent Data Analytics Platform
"""
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def display_header():
    """Display header without logo."""
    st.markdown("""
    <div class="app-header">
        <div class="header-content">
            <div class="app-title">
                <h1>DataChat AI</h1>
                <p>Data Analytics Assistant</p>
            </div>
        </div>
        <div class="bot-name">
            🤖 Assistant: DataBot
        </div>
    </div>
    """, unsafe_allow_html=True)


def display_welcome_message():
    """Display welcome message for new sessions."""
    st.markdown("""
    <div class="welcome-message">
        <div class="welcome-title">👋 Welcome to DataChat AI!</div>
        <div class="welcome-text">
            I'm DataBot, your intelligent Data analytics assistant powered by YASH Technologies.<br><br>
            
            I can help you with:
            • Query your Azure Synapse database using natural language
            • Analyze customer and sales data
            • Generate insights and charts from your business data
            • Provide time-based analytics and trends
            
            Available tables: sales_data, customer_data, sapproduct
            
            Just type your question below and I'll translate it into SQL and fetch the results for you!
        </div>
    </div>
    """, unsafe_allow_html=True)


def display_followup_questions(questions):
    """Display follow-up questions as clickable buttons."""
    if questions and len(questions) > 0:
        st.markdown("""
        <div class="followup-container">
            <div class="followup-title">Suggested follow-up questions:</div>
        </div>
        """, unsafe_allow_html=True)

        for i, question in enumerate(questions):
            if st.button(question, key=f"followup_{i}", width='stretch'):
                # Clear current follow-up questions
                st.session_state.current_followup_questions = []

                # Process the follow-up question
                logger.info(f"User clicked follow-up question: {question}")
                # Import here to avoid circular imports
                from main import process_user_input
                process_user_input(question)
                st.rerun()


def display_chat_message(message_data, is_user=True, message_index=0):
    """Display chat message with professional styling."""
    if is_user:
        st.markdown(f"""
        <div class="user-message">
            <strong>You:</strong><br>
            {message_data}
        </div>
        """, unsafe_allow_html=True)
    else:
        # Get response text
        response_text = message_data.get('response', message_data.get('content', ''))
        
        # Display bot response inside the styled box
        st.markdown(f"""
        <div class="bot-message">
            <div class="bot-label">🤖 DataBot</div>
            <div style="margin-top: 10px; line-height: 1.6;">
                {response_text.replace('**', '<strong>').replace('**', '</strong>').replace('\n', '<br>')}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Show SQL query
        if message_data.get('sql_query') and message_data.get('sql_query') not in ["Error occurred", "Error in SQL generation", ""]:
            with st.expander("🔍 Generated T-SQL Query", expanded=False):
                st.code(message_data.get('sql_query'), language='sql')

        # Display results table
        if message_data.get('dataframe') is not None and not message_data.get('dataframe').empty:
            df = message_data.get('dataframe')

            # Show data with pagination for large results
            if len(df) > 20:
                st.dataframe(df.head(20), width='stretch', hide_index=True)
                st.caption(f"Showing first 20 rows of {len(df)} total results")
            else:
                st.dataframe(df, width='stretch', hide_index=True)

            # Download button
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download Results as CSV",
                data=csv,
                file_name=f"synapse_query_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                key=f"download_{message_index}"
            )

        # Display generated chart
        chart_code = message_data.get('chart_code')
        if chart_code and chart_code.strip() and not chart_code.startswith("#"):
            with st.expander("📊 Generated Chart", expanded=True):
                try:
                    df_for_chart = message_data.get('dataframe')
                    if df_for_chart is not None and not df_for_chart.empty:
                        # Prepare the execution scope
                        exec_scope = {
                            'df': df_for_chart,
                            'pd': pd,
                            'plt': plt,
                            'np': np
                        }
                        # Execute the generated code
                        exec(chart_code, exec_scope)
                        
                        # Retrieve the figure object
                        fig = exec_scope.get('fig')
                        
                        if fig:
                            st.pyplot(fig)
                        else:
                            st.warning("Chart code was executed but did not produce a 'fig' object to display.")
                            st.code(chart_code, language='python')
                except Exception as e:
                    st.error(f"An error occurred while displaying the chart: {e}")
                    st.code(chart_code, language='python')

        # Display follow-up questions for the latest message
        if message_index == len(st.session_state.chat_history) - 1:
            follow_up_questions = message_data.get('follow_up_questions', [])
            if follow_up_questions:
                st.session_state.current_followup_questions = follow_up_questions