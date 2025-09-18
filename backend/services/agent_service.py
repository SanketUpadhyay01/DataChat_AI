"""
DataChat AI - Context-Aware Azure Synapse Agent Service
YASH Technologies - Intelligent Data Analytics Platform
"""
import uuid
import re
import pandas as pd
import numpy as np
import logging
from datetime import datetime
from typing import Dict, Any, List, Annotated, TypedDict, Literal
from io import StringIO

# LangChain and LangGraph components
from langchain_openai import AzureChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# LangGraph imports
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

from core.config import settings
from core.database import SynapseConnectionManager
from core.prompts import (
    ENHANCED_FEW_SHOT_EXAMPLES,
    GUARDRAILS_PROMPT, 
    MAPPING_SCHEMA_PROMPT,
    CHART_GENERATION_PROMPT,
    SQL_GENERATION_PROMPT,
    CONTEXT_DETECTION_PROMPT,
    VISUALIZATION_ANALYSIS_PROMPT,
    FOLLOWUP_GENERATION_PROMPT
)

logger = logging.getLogger(__name__)


# State definition for LangGraph with context and chart tracking
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    user_question: str
    sql_query: str
    query_result: pd.DataFrame
    final_response: str
    chart_code: str
    follow_up_questions: List[str]
    session_id: str
    error_message: str
    conversation_context: Dict[str, Any]
    previous_queries: List[str]
    is_valid_query: bool
    best_chart_type: str
    visualization_suggestion: str


class ContextAwareSynapseAgent:
    """SQL Agent for Azure Synapse with intelligent conversation context and smart charting."""

    def __init__(self):
        logger.info("Initializing Context-Aware Azure Synapse Agent")

        # Initialize database connection manager
        self.db_manager = SynapseConnectionManager()
        self.schema_info = self.db_manager.get_schema_info()

        # Initialize Azure OpenAI LLM
        self.llm = AzureChatOpenAI(
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            deployment_name=settings.AZURE_OPENAI_DEPLOYMENT,
            temperature=0
        )

        # Create the enhanced graph
        self.graph = self._create_graph()

        # Context tracking
        self.conversation_context = {}
        self.query_history = []
        logger.info("Context-Aware Azure Synapse Agent initialized successfully")

    def _create_graph(self) -> StateGraph:
        """Create the LangGraph workflow with charting capabilities."""
        logger.debug("Creating LangGraph workflow")
        workflow = StateGraph(AgentState)

        # Add nodes
        workflow.add_node("validate_query", self._validate_query)
        workflow.add_node("analyze_query", self._analyze_query)
        workflow.add_node("generate_sql", self._generate_sql)
        workflow.add_node("execute_sql", self._execute_sql)
        workflow.add_node("generate_response", self._generate_response)
        workflow.add_node("analyze_for_visualization", self._analyze_for_visualization)
        workflow.add_node("decide_to_generate_chart", self._decide_to_generate_chart)
        workflow.add_node("generate_chart", self._generate_chart)
        workflow.add_node("generate_followup", self._generate_followup_questions)
        workflow.add_node("handle_error", self._handle_error)
        workflow.add_node("handle_invalid", self._handle_invalid_query)

        # Define edges
        workflow.set_entry_point("validate_query")

        workflow.add_conditional_edges(
            "validate_query",
            self._check_query_validity,
            {
                "valid": "analyze_query",
                "invalid": "handle_invalid"
            }
        )

        workflow.add_edge("handle_invalid", END)
        workflow.add_edge("analyze_query", "generate_sql")
        workflow.add_edge("generate_sql", "execute_sql")

        workflow.add_conditional_edges(
            "execute_sql",
            self._check_sql_execution,
            {
                "success": "generate_response",
                "error": "handle_error"
            }
        )
        
        workflow.add_edge("generate_response", "analyze_for_visualization")
        workflow.add_edge("analyze_for_visualization", "decide_to_generate_chart")

        workflow.add_conditional_edges(
            "decide_to_generate_chart",
            self._should_generate_chart,
            {
                "generate": "generate_chart",
                "skip": "generate_followup"
            }
        )

        workflow.add_edge("generate_chart", "generate_followup")
        workflow.add_edge("handle_error", END)
        workflow.add_edge("generate_followup", END)

        return workflow.compile()

    def _validate_query(self, state: AgentState) -> AgentState:
        """Validate if the query is data-related using improved guardrails."""
        user_question = state["user_question"]
        logger.info(f"Validating user query: {user_question[:50]}...")

        validation_prompt = ChatPromptTemplate.from_template("""
{guardrails}

User query: "{user_question}"

Is this query related to database/data analysis that I should help with? Answer only "YES" or "NO".
""")

        formatted_prompt = validation_prompt.format(
            guardrails=GUARDRAILS_PROMPT,
            user_question=user_question
        )

        response = self.llm.invoke([HumanMessage(content=formatted_prompt)])
        is_valid = "YES" in response.content.upper()

        state["is_valid_query"] = is_valid
        logger.info(f"Query validation result: {'Valid' if is_valid else 'Invalid'}")
        return state

    def _check_query_validity(self, state: AgentState) -> Literal["valid", "invalid"]:
        """Check if query passed validation."""
        return "valid" if state["is_valid_query"] else "invalid"

    def _handle_invalid_query(self, state: AgentState) -> AgentState:
        """Handle non-data related queries."""
        logger.info("Handling invalid query - non-data related")
        state["final_response"] = """I'm DataBot, your specialized SQL analytics assistant for Data. I'm designed specifically to help you query and analyze your database. 

I can help you with:
• Customer information and analytics
• Sales and order data  
• Product performance metrics
• Time-based business insights
• Data filtering and aggregation
• Visualizing data results

Please ask me about your data, and I'll be happy to help!"""

        state["sql_query"] = ""
        state["query_result"] = pd.DataFrame()
        state["follow_up_questions"] = []
        state["chart_code"] = ""
        state["best_chart_type"] = ""
        state["visualization_suggestion"] = ""
        return state

    def _analyze_query(self, state: AgentState) -> AgentState:
        """Analyze query with intelligent context awareness."""
        user_question = state["user_question"]
        logger.info(f"Analyzing query for context: {user_question[:50]}...")

        # Update conversation context
        state["conversation_context"] = self.conversation_context
        state["previous_queries"] = self.query_history[-3:] if self.query_history else []

        # Intelligent context detection using LLM
        needs_context = False
        if self.conversation_context and self.query_history:
            context_detection_prompt = ChatPromptTemplate.from_template(CONTEXT_DETECTION_PROMPT)

            try:
                formatted_prompt = context_detection_prompt.format(
                    last_entity=self.conversation_context.get('last_entity', 'None'),
                    last_table=self.conversation_context.get('last_table', 'None'),
                    last_conditions=self.conversation_context.get('last_conditions', 'None'),
                    previous_queries='; '.join(self.query_history[-2:]) if self.query_history else 'None',
                    current_query=user_question
                )

                response = self.llm.invoke([HumanMessage(content=formatted_prompt)])
                needs_context = "YES" in response.content.upper()

                logger.info(f"Context detection result: {'Needs context' if needs_context else 'Independent query'}")

            except Exception as e:
                logger.error(f"Context detection failed: {e}")
                # Fallback to simple keyword detection
                context_keywords = ["next", "more", "continue", "that", "this", "previous", "same", "it", "them"]
                needs_context = any(keyword in user_question.lower() for keyword in context_keywords)

        state["conversation_context"]["needs_context"] = needs_context
        return state

    def _generate_sql(self, state: AgentState) -> AgentState:
        """Generate SQL with intelligent context awareness for Azure Synapse."""
        user_question = state["user_question"]
        current_date = datetime.now().strftime('%Y-%m-%d')
        context = state.get("conversation_context", {})
        previous_queries = state.get("previous_queries", [])

        logger.info(f"Generating SQL for: {user_question[:50]}...")

        # Build context-aware prompt only if context is actually needed
        context_info = ""
        if context.get("needs_context", False) and previous_queries:
            context_info = f"""
IMPORTANT - This query requires context from previous conversation:
- Last entity referenced: {context.get('last_entity', 'None')}
- Last table used: {context.get('last_table', 'None')}
- Last filter conditions: {context.get('last_conditions', 'None')}
- Previous SQL queries: {'; '.join(previous_queries[-2:])}

When user says "next", "more", or "continue", use OFFSET based on previous results.
When user refers to "that" or "this", use the entity from the previous context.
When user asks for comparisons with previous results, maintain the same filters.
"""
        else:
            context_info = """
This is an independent query that should be answered without reference to previous context.
Generate a complete SQL query based solely on the current user question.
"""

        sql_prompt = ChatPromptTemplate.from_template(SQL_GENERATION_PROMPT)

        try:
            formatted_prompt = sql_prompt.format(
                examples=ENHANCED_FEW_SHOT_EXAMPLES,
                schema=self.schema_info,
                context_info=context_info,
                current_date=current_date,
                user_question=user_question
            )

            response = self.llm.invoke([HumanMessage(content=formatted_prompt)])
            sql_query = response.content.strip()

            # Clean up the SQL query
            sql_query = re.sub(r'^```sql\n?', '', sql_query)
            sql_query = re.sub(r'\n?```$', '', sql_query)
            sql_query = sql_query.strip()

            # Update context only if this was a contextual query or if it establishes new context
            if context.get("needs_context", False) or self._establishes_new_context(sql_query):
                self._update_context_from_sql(sql_query)

            state["sql_query"] = sql_query

            # Add to query history
            self.query_history.append(sql_query)

            logger.info(f"SQL generated successfully: {sql_query[:100]}...")

        except Exception as e:
            logger.error(f"SQL generation failed: {e}")
            state["error_message"] = f"Failed to generate SQL query: {str(e)}"
            state["sql_query"] = "Error in SQL generation"

        return state

    def _establishes_new_context(self, sql_query: str) -> bool:
        """Check if the SQL query establishes new context for future queries."""
        # Check if query has specific filters or references that could be useful for context
        context_indicators = [
            r"WHERE.*=.*'[^']+'",  # Specific string filters
            r"WHERE.*LIKE.*'%.*%'",  # Pattern searches
            r"ProductName\s*=",  # Product-specific queries
            r"CustomerName\s*=",  # Customer-specific queries
            r"TOP\s+\d+",  # Pagination queries
        ]

        for pattern in context_indicators:
            if re.search(pattern, sql_query, re.IGNORECASE):
                return True

        return False

    def _update_context_from_sql(self, sql_query: str):
        """Extract and update conversation context from SQL query."""
        logger.debug("Updating conversation context from SQL query")

        # Extract table names
        table_pattern = r'FROM\s+(?:dbo\.)?(\w+)'
        tables = re.findall(table_pattern, sql_query, re.IGNORECASE)
        if tables:
            self.conversation_context['last_table'] = tables[0]

        # Extract entity references
        entity_pattern = r"'([^']+)'"
        entities = re.findall(entity_pattern, sql_query)
        if entities:
            self.conversation_context['last_entity'] = entities[0]

        # Extract conditions
        where_pattern = r'WHERE\s+(.+?)(?:GROUP|ORDER|OFFSET|$)'
        conditions = re.findall(where_pattern, sql_query, re.IGNORECASE | re.DOTALL)
        if conditions:
            self.conversation_context['last_conditions'] = conditions[0].strip()

        # Track pagination for Azure Synapse
        if "TOP" in sql_query.upper():
            top_pattern = r'TOP\s+(\d+)'
            tops = re.findall(top_pattern, sql_query, re.IGNORECASE)
            if tops:
                self.conversation_context['last_limit'] = int(tops[0])

        if "OFFSET" in sql_query.upper():
            offset_pattern = r'OFFSET\s+(\d+)'
            offsets = re.findall(offset_pattern, sql_query, re.IGNORECASE)
            if offsets:
                self.conversation_context['last_offset'] = int(offsets[0])
        else:
            self.conversation_context['last_offset'] = 0

        logger.debug("Conversation context updated successfully")

    def _execute_sql(self, state: AgentState) -> AgentState:
        """Execute the SQL query on Azure Synapse."""
        try:
            if state["sql_query"] == "Error in SQL generation":
                state["error_message"] = "Cannot execute query due to SQL generation error"
                logger.error("Cannot execute query due to SQL generation error")
                return state

            logger.info("Executing SQL query on Azure Synapse")
            result_df = self.db_manager.execute_query(state["sql_query"])
            state["query_result"] = result_df

            # Update context with result count
            self.conversation_context['last_result_count'] = len(result_df)

            state["error_message"] = ""
            logger.info(f"SQL execution successful, returned {len(result_df)} rows")

        except Exception as e:
            error_msg = str(e)
            state["error_message"] = error_msg
            logger.error(f"SQL execution error: {error_msg}")

        return state

    def _check_sql_execution(self, state: AgentState) -> Literal["success", "error"]:
        """Check if SQL execution was successful."""
        return "success" if not state.get("error_message") else "error"
    
    def _generate_response(self, state: AgentState) -> AgentState:
        """Generate intelligent response with professional tone and automated insights."""
        query_result = state["query_result"]
        user_question = state["user_question"]

        logger.info("Generating professional response with data insights")

        if query_result.empty:
            # Professional response for empty results
            date_keywords = ["today", "yesterday", "last", "this", "month", "year", "week", "day", "date", "ytd", "quarter"]
            is_date_query = any(keyword in user_question.lower() for keyword in date_keywords)

            if is_date_query:
                response = """Certainly! I've executed your query, but I couldn't find any data for the specified time period. This could indicate:

• No transactions were recorded during this timeframe
• The date range might be outside our available data scope
• You might want to consider broadening the date range

I'd be happy to help you explore a different time frame or adjust the query parameters."""
            else:
                response = """Certainly! I've processed your request, but no data matches your current criteria. This could be due to:

• The specific item or entity you're looking for doesn't exist in our records
• The applied filters may be too restrictive
• There might be a variation in naming or spelling

Would you like me to help you explore available options or modify the search criteria?"""

            state["final_response"] = response
            logger.info("Generated professional response for empty result set")
        else:
            try:
                # Generate professional response with automated insights
                df = query_result
                response_parts = []
                
                # Professional opening based on result count
                if len(df) == 1:
                    response_parts.append("Certainly! I found exactly 1 record that matches your query.")
                elif len(df) <= 10:
                    response_parts.append(f"Certainly! I've retrieved {len(df)} records that match your criteria.")
                elif len(df) <= 100:
                    response_parts.append(f"Excellent! I found {len(df)} records matching your query parameters.")
                else:
                    response_parts.append(f"Great! I've successfully retrieved {len(df)} records from the database.")

                # Generate automated insights without sending data to LLM
                insights = self._generate_automated_insights(df, user_question)
                
                if insights:
                    response_parts.append("\n\n**Key Insights:**")
                    response_parts.extend([f"\n{insight}" for insight in insights])

                # Add contextual information based on data structure
                context_info = self._generate_contextual_info(df)
                
                if context_info:
                    response_parts.append(f"\n\n**Data Overview:** {context_info}")

                # Professional closing
                if len(df) > 20:
                    response_parts.append(f"\n\nI'm displaying the first 20 rows for optimal viewing. The complete dataset contains {len(df)} records and is available for download.")
                
                final_response = "".join(response_parts)
                state["final_response"] = final_response
                
                logger.info(f"Generated professional response with insights for {len(df)} records")

            except Exception as e:
                logger.error(f"Response generation failed: {e}")
                state["final_response"] = f"Certainly! I've successfully retrieved {len(query_result)} records from your database. The data is ready for your review."

        return state
    
    def _generate_automated_insights(self, df: pd.DataFrame, user_question: str) -> List[str]:
        """Generate automated insights from dataframe without using LLM."""
        insights = []
        
        try:
            # Numeric column insights
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols[:3]:  # Limit to first 3 numeric columns
                if df[col].notna().sum() > 0:  # Check if column has non-null values
                    total = df[col].sum()
                    avg = df[col].mean()
                    max_val = df[col].max()
                    min_val = df[col].min()
                    
                    if 'sales' in col.lower() or 'amount' in col.lower() or 'revenue' in col.lower() or 'volume' in col.lower():
                        insights.append(f"• Total {col}: {total:,.0f} | Average per record: {avg:,.0f}")
                    elif 'count' in col.lower() or 'quantity' in col.lower():
                        insights.append(f"• {col} ranges from {min_val:,.0f} to {max_val:,.0f} (Average: {avg:,.0f})")
                    else:
                        insights.append(f"• {col} - Min: {min_val:,.0f}, Max: {max_val:,.0f}, Average: {avg:,.0f}")

            # Categorical column insights
            categorical_cols = df.select_dtypes(include=['object', 'string']).columns
            for col in categorical_cols[:2]:  # Limit to first 2 categorical columns
                if df[col].notna().sum() > 0:
                    unique_count = df[col].nunique()
                    
                    if unique_count <= 10:
                        value_counts = df[col].value_counts().head(3)
                        top_items = ", ".join([f"{val} ({count:,})" for val, count in value_counts.items()])
                        insights.append(f"• {col} breakdown: {top_items}")
                    else:
                        top_category = df[col].mode().iloc[0] if len(df[col].mode()) > 0 else "N/A"
                        insights.append(f"• {col}: {unique_count} unique values (Most frequent: {top_category})")

            # Special business insights based on common column patterns
            if any('quarter' in col.lower() for col in df.columns):
                quarter_col = [col for col in df.columns if 'quarter' in col.lower()][0]
                if quarter_col in df.columns:
                    quarters = df[quarter_col].unique()
                    if len(quarters) > 1:
                        # Calculate growth between quarters if numeric data exists
                        numeric_cols_for_growth = [col for col in numeric_cols if col != quarter_col]
                        if numeric_cols_for_growth:
                            for col in numeric_cols_for_growth[:1]:  # Just first numeric column
                                quarter_totals = df.groupby(quarter_col)[col].sum().sort_index()
                                if len(quarter_totals) >= 2:
                                    latest_quarters = quarter_totals.tail(2)
                                    if len(latest_quarters) == 2:
                                        growth = ((latest_quarters.iloc[-1] - latest_quarters.iloc[-2]) / latest_quarters.iloc[-2]) * 100
                                        direction = "increased" if growth > 0 else "decreased"
                                        insights.append(f"• Quarter-over-quarter: {col} {direction} by {abs(growth):.1f}%")

            # Region/Country analysis if available
            region_cols = [col for col in df.columns if any(word in col.lower() for word in ['region', 'country', 'area'])]
            if region_cols and numeric_cols:
                region_col = region_cols[0]
                value_col = numeric_cols[0]
                top_regions = df.groupby(region_col)[value_col].sum().nlargest(3)
                if len(top_regions) > 1:
                    top_region_str = ", ".join([f"{region} ({value:,.0f})" for region, value in top_regions.items()])
                    insights.append(f"• Top performing regions: {top_region_str}")

        except Exception as e:
            logger.error(f"Error generating automated insights: {e}")
            # Return a basic insight as fallback
            insights.append(f"• Dataset contains {len(df)} records across {len(df.columns)} fields")

        return insights[:4]  # Limit to 4 insights max

    def _generate_contextual_info(self, df: pd.DataFrame) -> str:
        """Generate contextual information about the dataset structure."""
        try:
            info_parts = []
            
            # Basic structure info
            info_parts.append(f"{len(df):,} records with {len(df.columns)} columns")
            
            # Column types summary
            numeric_count = len(df.select_dtypes(include=[np.number]).columns)
            text_count = len(df.select_dtypes(include=['object', 'string']).columns)
            date_count = len(df.select_dtypes(include=['datetime64']).columns)
            
            type_info = []
            if numeric_count > 0:
                type_info.append(f"{numeric_count} numeric")
            if text_count > 0:
                type_info.append(f"{text_count} text")
            if date_count > 0:
                type_info.append(f"{date_count} date")
            
            if type_info:
                info_parts.append(f"({', '.join(type_info)} fields)")
            
            return " ".join(info_parts)
            
        except Exception as e:
            logger.error(f"Error generating contextual info: {e}")
            return f"{len(df):,} records available for analysis"

    def _analyze_for_visualization(self, state: AgentState) -> AgentState:
        """Analyze data to determine best visualization and create suggestion."""
        query_result = state["query_result"]
        user_question = state["user_question"]
        sql_query = state["sql_query"]
        
        logger.info("Analyzing data for visualization recommendations")
        
        # Initialize with defaults
        state["best_chart_type"] = ""
        state["visualization_suggestion"] = ""
        
        # Only analyze if we have data and the query wasn't explicitly asking for a chart
        if query_result.empty:
            return state
            
        chart_keywords = ["chart", "plot", "graph", "visualize", "diagram", "bar", "pie", "line"]
        if any(keyword in user_question.lower() for keyword in chart_keywords):
            # User already asked for a chart, skip analysis
            return state

        try:
            # Create a string buffer to capture dataframe info
            buffer = StringIO()
            query_result.info(buf=buffer)
            info_str = buffer.getvalue()
            
            # Get basic stats about the data
            columns = query_result.columns.tolist()
            num_rows = len(query_result)
            
            # Create analysis prompt
            analysis_prompt = ChatPromptTemplate.from_template(VISUALIZATION_ANALYSIS_PROMPT)

            formatted_prompt = analysis_prompt.format(
                user_question=user_question,
                sql_query=sql_query,
                columns=columns,
                num_rows=num_rows,
                info_str=info_str[:500]  # Limit info string length
            )

            response = self.llm.invoke([HumanMessage(content=formatted_prompt)])
            
            # Parse the response
            lines = response.content.strip().split('\n')
            recommend = "NO"
            chart_type = ""
            suggestion = ""
            
            for line in lines:
                if line.startswith("RECOMMEND:"):
                    recommend = line.split(":", 1)[1].strip()
                elif line.startswith("CHART_TYPE:"):
                    chart_type = line.split(":", 1)[1].strip()
                elif line.startswith("SUGGESTION:"):
                    suggestion = line.split(":", 1)[1].strip()
            
            if recommend.upper() == "YES" and chart_type and suggestion:
                state["best_chart_type"] = chart_type
                state["visualization_suggestion"] = suggestion
                logger.info(f"Visualization recommended: {chart_type} - {suggestion}")
            else:
                logger.info("No visualization recommended for this data")

        except Exception as e:
            logger.error(f"Visualization analysis failed: {e}")
            # Continue without visualization recommendation
            
        return state

    def _decide_to_generate_chart(self, state: AgentState) -> AgentState:
        """Decide if a chart should be generated based on the user query."""
        user_question = state["user_question"]
        query_result = state["query_result"]
        
        # Expanded chart keywords detection
        chart_keywords = [
            "chart", "plot", "graph", "visualize", "diagram", "bar", "pie", "line", 
            "histogram", "show", "display", "trend", "comparison", "compare",
            "visual", "see a", "create a", "generate a", "make a"
        ]
        
        # Check if user explicitly asked for visualization
        user_question_lower = user_question.lower()
        explicit_chart_request = any(keyword in user_question_lower for keyword in chart_keywords)
        
        # Also check for visualization patterns like "would you like to see a bar chart"
        visualization_patterns = [
            "bar chart", "pie chart", "line chart", "histogram", "box plot",
            "visualize the", "see a chart", "show a graph", "create a plot"
        ]
        
        pattern_match = any(pattern in user_question_lower for pattern in visualization_patterns)
        
        # Only generate a chart if the user asked for one and there's data
        if (explicit_chart_request or pattern_match) and not query_result.empty:
            state["conversation_context"]["should_chart"] = "generate"
            logger.info(f"Decision: Generate chart for request: {user_question}")
        else:
            state["conversation_context"]["should_chart"] = "skip"
            logger.info("Decision: Skip chart generation.")
        
        return state

    def _should_generate_chart(self, state: AgentState) -> Literal["generate", "skip"]:
        """Return the decision on whether to generate a chart."""
        return state["conversation_context"].get("should_chart", "skip")

    def _extract_code_from_response(self, llm_response: str) -> str:
        """Filters and extracts a Python code block from a raw LLM response string."""
        pattern = r"```(?:python)?\s*(.*?)```"
        match = re.search(pattern, llm_response, re.DOTALL)
        if match:
            return match.group(1).strip()
        return ""

    def _generate_chart(self, state: AgentState) -> AgentState:
        """Generate Python code for a chart using Matplotlib with intelligent chart type selection."""
        user_question = state["user_question"]
        df = state["query_result"]
        columns = df.columns.tolist()
        
        # Use the recommended chart type if available, otherwise let LLM decide
        recommended_chart_type = state.get("best_chart_type", "")
        
        logger.info(f"Generating chart code for: {user_question[:50]}... (Recommended type: {recommended_chart_type})")

        # Create a string buffer to capture dataframe info
        buffer = StringIO()
        df.info(buf=buffer)
        info_str = buffer.getvalue()

        # Context-aware prompt for chart generation
        chart_prompt = ChatPromptTemplate.from_template(CHART_GENERATION_PROMPT)

        try:
            formatted_prompt = chart_prompt.format(
                user_question=user_question,
                sql_query=state.get("sql_query", "Not available"),
                recommended_chart_type=recommended_chart_type,
                columns=df.columns.tolist(),
                info_str=info_str,
                mapping_prompt=MAPPING_SCHEMA_PROMPT
            )

            response = self.llm.invoke([HumanMessage(content=formatted_prompt)])
            chart_code = self._extract_code_from_response(response.content)

            state["chart_code"] = chart_code
            logger.info(f"Chart code generated successfully: {chart_code[:100]}...")

        except Exception as e:
            logger.error(f"Chart code generation failed: {e}")
            state["chart_code"] = "# Error generating chart code."

        return state

    def _generate_followup_questions(self, state: AgentState) -> AgentState:
        """Generate ONE visualization question and TWO data insight questions."""
        user_question = state["user_question"]
        sql_query = state["sql_query"]
        query_result = state["query_result"]
        visualization_suggestion = state.get("visualization_suggestion", "")

        logger.info("Generating follow-up questions")

        try:
            if query_result.empty or state.get("error_message"):
                state["follow_up_questions"] = []
                return state

            # Build context for follow-up generation
            columns_info = ", ".join(query_result.columns.tolist())
            sample_data = query_result.head(3).to_dict('records') if len(query_result) > 0 else []

            # Check if user already asked for visualization
            chart_keywords = ["chart", "plot", "graph", "visualize", "diagram", "bar", "pie", "line"]
            user_asked_for_chart = any(keyword in user_question.lower() for keyword in chart_keywords)

            if user_asked_for_chart:
                # If user already asked for visualization, generate 3 data insight questions
                followup_prompt = ChatPromptTemplate.from_template("""
Based on the user's question and the query results, generate 3 intelligent follow-up questions that help explore the data deeper.

User Question: {user_question}
SQL Query: {sql_query}
Result Columns: {columns}
Sample Data: {sample_data}
Record Count: {record_count}

Since the user already requested a visualization, generate 3 data analysis questions that:
1. Explore different time periods or filters
2. Suggest comparisons with other categories
3. Recommend deeper analysis or related insights

Return exactly 3 follow-up questions, one per line, without numbering or bullets.
""")
            else:
                # Generate 1 visualization + 2 data questions
                followup_prompt = ChatPromptTemplate.from_template(FOLLOWUP_GENERATION_PROMPT)

            formatted_prompt = followup_prompt.format(
                user_question=user_question,
                sql_query=sql_query,
                columns=columns_info,
                sample_data=str(sample_data)[:500],  # Limit sample data size
                record_count=len(query_result),
                visualization_suggestion=visualization_suggestion if not user_asked_for_chart else ""
            )

            response = self.llm.invoke([HumanMessage(content=formatted_prompt)])

            # Parse follow-up questions
            questions = [q.strip() for q in response.content.strip().split('\n') if q.strip()]
            questions = [q for q in questions if q and not q.startswith(('1.', '2.', '3.', '-', '•'))]

            # Clean up questions and ensure exactly 3
            clean_questions = []
            for q in questions[:3]:
                q = q.strip()
                if q and not q.endswith('?'):
                    q += '?'
                clean_questions.append(q)

            # If we don't have a visualization question as first and user didn't ask for chart, add one
            if not user_asked_for_chart:
                viz_keywords = ["chart", "plot", "graph", "visualiz", "diagram"]
                has_viz_question = any(any(keyword in q.lower() for keyword in viz_keywords) for q in clean_questions)
                
                if not has_viz_question:
                    # Create a default visualization question
                    default_viz = visualization_suggestion if visualization_suggestion else "Would you like to see a chart to visualize this data?"
                    clean_questions.insert(0, default_viz)
                    clean_questions = clean_questions[:3]  # Keep only 3

            # Ensure we have exactly 3 questions
            while len(clean_questions) < 3:
                clean_questions.append("What other insights would you like to explore from this data?")

            state["follow_up_questions"] = clean_questions[:3]
            logger.info(f"Generated {len(clean_questions)} follow-up questions")

        except Exception as e:
            logger.error(f"Follow-up generation failed: {e}")
            # Fallback: ensure we have at least a visualization question if user didn't ask for chart
            chart_keywords = ["chart", "plot", "graph", "visualize", "diagram", "bar", "pie", "line"]
            user_asked_for_chart = any(keyword in user_question.lower() for keyword in chart_keywords)
            
            if not user_asked_for_chart and visualization_suggestion:
                state["follow_up_questions"] = [
                    visualization_suggestion,
                    "What trends can you identify in this data?",
                    "How does this compare to other time periods?"
                ]
            else:
                state["follow_up_questions"] = [
                    "What other insights would you like to explore?",
                    "Would you like to filter this data differently?",
                    "How does this compare to other categories?"
                ]

        return state

    def _handle_error(self, state: AgentState) -> AgentState:
        """Handle SQL execution errors gracefully."""
        error_message = state["error_message"]
        logger.info(f"Handling SQL execution error: {error_message[:100]}...")

        # Provide user-friendly error messages
        if "table" in error_message.lower() and ("doesn't exist" in error_message.lower() or "invalid" in error_message.lower()):
            user_message = """I encountered an issue accessing the data. It seems the table structure might have changed. 

Please verify:
• The table names are correct
• You're asking about available data categories

Available tables: sales_data, customer_data, sapproduct

Let me know if you'd like to see what data is available in the system."""

        elif "column" in error_message.lower() and ("unknown" in error_message.lower() or "invalid" in error_message.lower()):
            user_message = """I couldn't find the specific field you're asking about. 

This might be because:
• The field name is different in our database
• This information might be stored under a different category

Try rephrasing your query or ask me what information is available."""

        elif "syntax error" in error_message.lower():
            user_message = """I had trouble understanding the structure of your query. 

Could you please:
• Simplify your question
• Ask about one thing at a time
• Use clear entity names (customer names, product names, etc.)"""

        elif "type clash" in error_message.lower() or "incompatible" in error_message.lower():
            user_message = """I encountered a data type compatibility issue in the query. 

This might be due to:
• Mixing different types of data in the same result
• Complex comparison operations

Let me try a different approach. Could you rephrase your question more specifically?"""

        else:
            user_message = """I encountered an issue processing your request. 

This might be temporary. Please try:
• Rephrasing your question
• Being more specific about what data you need
• Asking for a smaller data range

If the issue persists, please contact support."""

        state["final_response"] = user_message
        state["follow_up_questions"] = []
        return state

    def process_query(self, user_question: str, session_id: str = None) -> Dict[str, Any]:
        """Process user query through the workflow."""
        logger.info(f"Processing user query: {user_question[:100]}...")

        initial_state = AgentState(
            messages=[HumanMessage(content=user_question)],
            user_question=user_question,
            sql_query="",
            query_result=pd.DataFrame(),
            final_response="",
            chart_code="",
            follow_up_questions=[],
            session_id=session_id or str(uuid.uuid4()),
            error_message="",
            conversation_context=self.conversation_context,
            previous_queries=self.query_history[-3:] if self.query_history else [],
            is_valid_query=True,
            best_chart_type="",
            visualization_suggestion=""
        )

        try:
            final_state = self.graph.invoke(initial_state)

            result = {
                'success': True,
                'user_input': user_question,
                'sql_query': final_state["sql_query"],
                'dataframe': final_state["query_result"],
                'chart_code': final_state["chart_code"],
                'follow_up_questions': final_state["follow_up_questions"],
                'response': final_state["final_response"],
                'results_count': len(final_state["query_result"]) if not final_state["query_result"].empty else 0,
                'session_id': final_state["session_id"],
                'best_chart_type': final_state.get("best_chart_type", ""),
                'visualization_suggestion': final_state.get("visualization_suggestion", "")
            }

            logger.info(f"Query processed successfully. Results: {result['results_count']} rows")
            return result

        except Exception as e:
            logger.error(f"Error in workflow: {e}")
            return {
                'success': False,
                'user_input': user_question,
                'sql_query': "Error occurred",
                'dataframe': pd.DataFrame(),
                'chart_code': "",
                'follow_up_questions': [],
                'response': "I apologize, but I encountered an unexpected error. Please try again or rephrase your question.",
                'results_count': 0,
                'session_id': session_id or str(uuid.uuid4()),
                'best_chart_type': "",
                'visualization_suggestion': ""
            }

    def get_schema_info(self) -> str:
        """Get database schema information."""
        return self.schema_info

    def reset_context(self):
        """Reset conversation context for new session."""
        self.conversation_context = {}
        self.query_history = []
        logger.info("Agent context reset for new session")