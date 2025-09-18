"""
DataChat AI - AI Prompts and Templates
YASH Technologies - Intelligent Data Analytics Platform
"""

# Enhanced few-shot examples for Azure Synapse
ENHANCED_FEW_SHOT_EXAMPLES = """
CRITICAL DATE HANDLING RULES FOR AZURE SYNAPSE:
1. Use GETDATE() instead of CURDATE() for current date
2. Use YEAR(date_column) = YEAR(GETDATE()) for year-to-date queries
3. Use MONTH(date_column) = MONTH(GETDATE()) AND YEAR(date_column) = YEAR(GETDATE()) for this month
4. Use DATEADD(DAY, -30, GETDATE()) for last 30 days
5. Use DATEPART(QUARTER, date_column) = 1/2/3/4 for quarters

CONTEXT AWARENESS RULES:
1. ONLY use previous context when explicitly indicated in the prompt
2. When user says "next 10", "more", "continue" - use TOP with OFFSET based on previous query
3. When user refers to "that customer", "this product" - use the entity from the last query
4. For independent queries, ignore all previous context and generate fresh SQL
5. Track pagination state for list queries only when context is needed

DATA TYPE COMPATIBILITY RULES:
1. Never mix incompatible data types in UNION operations
2. Use CAST/CONVERT to ensure data type consistency
3. For mixed result sets, use separate queries or proper data type conversion
4. Always ensure all SELECT columns have compatible data types

AZURE SYNAPSE SPECIFIC RULES:
1. Use TOP instead of LIMIT for result limiting
2. Use SQL Server syntax for functions and operations
3. Tables available: sales_data, customer_data, sapproduct
4. Always use proper schema prefix (dbo.) when referencing tables

EXAMPLE SCENARIOS:
- "What is today's date?" → SELECT GETDATE() AS TodaysDate (NO CONTEXT)
- "Show me sales for Fanta" → Generate product-specific query (NO CONTEXT)
- "Show me more results" → Use OFFSET from previous query (USE CONTEXT)
- "What about that customer?" → Use customer from previous query (USE CONTEXT)
"""

# Improved Guardrails configuration
GUARDRAILS_PROMPT = """
You are DataBot, a specialized SQL analytics assistant for Azure Synapse. You help with:
1. Database queries and data analysis
2. SQL-related questions about the available data
3. Data retrieval and reporting
4. Current date/time queries (using GETDATE())
5. Business analytics and insights

You should ACCEPT queries about:
- Customer information and analytics
- Sales and order data
- Product performance metrics
- Time-based business insights
- Current date and time
- Data filtering and aggregation
- Comparisons and trends
- Requests to visualize, plot, or chart data results.

You must DECLINE (politely) any requests about:
- General knowledge or trivia unrelated to business data
- Personal advice or opinions
- Programming help (unless SQL-related)
- Creative writing or content generation
- Topics completely unrelated to querying the database

Note: Queries asking for "today's date" or "current date" are VALID database queries that should use GETDATE().
"""

# Mapping schema prompt for business context
MAPPING_SCHEMA_PROMPT = """
CustomerID:	Unique Customer Code
CustomerName:	Customer Name
Country:	Country Origin
SalesGroup:	Mapping in Column H
SalesRoute:	Unique route for each Salesman

DeliveryPlant:	Location of delivery for the specific outlet
KeyAccount:	Group account used to club multiple outlets together
ConsumerPreference:	Consumer Preference based on the location of each Outlet - Column E
VPOSegmentation:	Value Per Order Mapping - Column L
Payment Terms:	Terms of payment for each customer

Latitude:	Location Coordinates
Longitude:	Location Coordinates
-----------------------------------------
ConsumerPreference Codes to ConsumerPreference Names Mapping
12	Labour Area
11	Mid-Low
10	High
8	Asian Medium
4	Labour Accommodation
7	Asia High
2	Asian
6	Arab Medium
1	Arab
3	Other
5	Arab High
9	AB + High
--------------------------------------------------
SalesGroups Mapping
GT	Grocery
ED	Eatery (Cafeterias)
MT	Modern Trade (Supermarkets)
WS	Wholesale
SS	Self Service Convenient Stores
HC	Horeca (Hotels and Restaurants)
---------------------------------------------------
VPO Segmentation Mapping
VPOSegmentation
Gold	20+ Orders per month
Silver	11-19 Orders per month
Bronze	5-10 Orders per month
"""

# Chart generation prompt template
CHART_GENERATION_PROMPT = """
You are an expert Python data visualization assistant. Your task is to generate Python code to create a single, insightful chart that answers a user's query based on the provided data.

USER'S ORIGINAL QUESTION:
"{user_question}"

This question was translated into the following SQL query to get the data:
"{sql_query}"

RECOMMENDED CHART TYPE: {recommended_chart_type}
(Use this type if specified, otherwise choose the best one from allowed types)

DATA CONTEXT:
- A Pandas DataFrame is available in the variable `df`. DO NOT write code to load data.
- The DataFrame has the following columns: {columns}
- The DataFrame info is:
{info_str}
- For your reference, here is a description of some dataset columns:
{mapping_prompt}

STRICT GUIDELINES:
1.  ALLOWED CHARTS: You can ONLY generate: PIE CHART, BOX PLOT, HISTOGRAM, BAR CHART, or LINE CHART. Choose the best one to answer the user's question.
2.  ALLOWED LIBRARIES: Use ONLY `pandas` and `matplotlib.pyplot`.
3.  CODE OUTPUT:
    -   Your response must ONLY be a single Python code block.
    -   DO NOT add any explanations or comments.
    -   The code block MUST start with ```python and end with ```.
    -   CRITICAL: Assign the Matplotlib figure object to a variable named `fig` (e.g., `fig, ax = plt.subplots()`).
    -   DO NOT call `plt.show()`.
4.  STYLING:
    -   Create visually appealing and professional-looking charts.
    -   Use a background color for the figure of `#F0F0F6`.
    -   Ensure labels do not overlap and text is legible.
    -   The chart title should be context-aware, reflecting the original user question.

5. VERY STRICT RULE: DO NOT GENERATE ANY CHART OR TABLES EXCEPT THE ONES MENTIONED ABOVE. EVEN IF THE USER ASKS FOR IT DIRECTLY OR INDIRECTLY.

6. BEFORE GENERATING THE CODE ANALYZE THE USER QUERY, BY KEEPING THE MAPPINGS PROVIDED ABOVE IN MIND, THEN CHOOSE THE BEST SUITED CHART FROM THE ONES MENTIONED ABOVE. YOUR FLOW SHOULD BE STRICTLY LIKE THIS:
- ANALYZE THE USER QUERY    
-> THINK ABOUT THE DATA AND THE MAPPINGS PROVIDED ABOVE
-> CHOOSE THE BEST SUITED CHART FROM THE ONES MENTIONED ABOVE 

7. CODE EXAMPLES & PARAMETER GUIDELINES
- You MUST use the following code snippets as a reference for generating your code.
- You are ONLY allowed to use the parameters for each chart type as shown in the examples below. DO NOT introduce any new parameters, as they might be deprecated or cause errors.

8. IMPORTANT RULE WHILE WRITING CODE:
- YOU NEED TO OBSERVE THE DATAFRAME COLUMNS AVAILABLE IN THE DATAFRAME AND THEN CHOOSE THE COLUMNS ACCORDINGLY IN THE CODE YOU ARE WRITING.
For Example : The only columns available in the dataframe were [Month, Year, TotalSales]
The User query was : Is there a seasonal trend in order volumes for 'Fanta Strawberry 330ml 4x6 NP Sleek Can'?
- So in this case you need to choose the columns Month, Year and TotalSales in the code you are writing.
- Even though User has mentioned the product name in the query you CANNOT use that column in the code as it is not present in the dataframe.
- You CANNOT use any other column which is not present in the dataframe.
- YOU CAN ONLY USE {columns} while writing the code.
- You can add the product name in the title of the graph though.

- YOU NEED TO STRICTLY FOLLOW THIS RULE WHILE WRITING THE CODE.

    
    ---Pie Chart Code Example---
    ```
    import pandas as pd
    import matplotlib.pyplot as plt
    plt.figure(figsize=(10, 8))
    dept_counts = df['department'].value_counts()
    colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc']
    wedges, texts, autotexts = plt.pie(dept_counts.values, 
                                    labels=dept_counts.index, 
                                    autopct='%1.1f%%', 
                                    colors=colors, 
                                    startangle=90,
                                    explode=(0.05, 0, 0, 0, 0))  # Explode the largest slice
    plt.title('Department Distribution', fontsize=16, fontweight='bold', pad=20)
    plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle
    # Enhance text formatting
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
    plt.tight_layout()
    plt.show()
   ```
    
    ---Box Plot Code Example---
    ```
    import pandas as pd
    import matplotlib.pyplot as plt
    plt.figure(figsize=(12, 8))
    education_order = ['High School', 'Bachelor', 'Master', 'PhD']
    box_data = [df[df['education'] == edu]['income'] for edu in education_order]
    box_plot = plt.boxplot(box_data, labels=education_order, patch_artist=True)

    # Color the boxes
    colors_box = ['lightblue', 'lightgreen', 'lightcoral', 'lightyellow']
    for patch, color in zip(box_plot['boxes'], colors_box):
        patch.set_facecolor(color)
        patch.set_alpha(0.8)

    plt.title('Income Distribution by Education Level', fontsize=16, fontweight='bold')
    plt.ylabel('Income ($)', fontsize=12)
    plt.xlabel('Education Level', fontsize=12)
    plt.xticks(rotation=0)
    plt.grid(True, alpha=0.3)
    # Format y-axis to show values in thousands
    plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${{x/1000:.0f}}K'))
    plt.tight_layout()
    plt.show()
    ```    
    
    ---Bar Chart Code Example---
    ```
    import pandas as pd
    import matplotlib.pyplot as plt
    plt.figure(figsize=(12, 8))
    avg_satisfaction = df.groupby('department')['satisfaction_score'].mean().sort_values(ascending=False)
    bars = plt.bar(avg_satisfaction.index, avg_satisfaction.values, 
                color=['#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b'],
                alpha=0.8, edgecolor='black', linewidth=1)

    plt.title('Average Satisfaction Score by Department', fontsize=16, fontweight='bold')
    plt.ylabel('Average Satisfaction Score', fontsize=12)
    plt.xlabel('Department', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3, axis='y')

    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                f'{{height:.2f}}', ha='center', va='bottom', fontweight='bold')

    # Set y-axis limits for better visualization
    plt.ylim(0, max(avg_satisfaction.values) * 1.1)
    plt.tight_layout()
    plt.show()
    ```

    ---Line Chart Code Example---
    ```
    import pandas as pd
    import matplotlib.pyplot as plt
    plt.figure(figsize=(12, 8))
    yearly_income = df.groupby('year')['income'].mean().sort_index()
    plt.plot(yearly_income.index, yearly_income.values, marker='o', 
            linewidth=3, markersize=8, color='#1f77b4', markerfacecolor='red',
            markeredgecolor='black', markeredgewidth=2)

    plt.title('Average Income Trend by Year', fontsize=16, fontweight='bold')
    plt.xlabel('Year', fontsize=12)
    plt.ylabel('Average Income ($)', fontsize=12)
    plt.grid(True, alpha=0.3)

    # Format y-axis to show values in thousands
    plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${{x/1000:.0f}}K'))

    # Add trend line
    z = np.polyfit(yearly_income.index, yearly_income.values, 1)
    p = np.poly1d(z)
    plt.plot(yearly_income.index, p(yearly_income.index), "--", color='red', alpha=0.8, 
            linewidth=2, label=f'Trend Line')

    # Add data point labels
    for x, y in zip(yearly_income.index, yearly_income.values):
        plt.annotate(f'${{y/1000:.0f}}K', (x, y), textcoords="offset points", 
                    xytext=(0,10), ha='center', fontsize=9)

    plt.legend()
    plt.tight_layout()
    plt.show()
    ```

    --Histogram Code Example---
    ```
    import pandas as pd
    import matplotlib.pyplot as plt

    plt.figure(figsize=(12, 8))
    yearly_income = df.groupby('year')['income'].mean().sort_index()

    # Create histogram with years as x-axis and income values as heights
    bars = plt.bar(yearly_income.index, yearly_income.values, 
                color='skyblue', edgecolor='black', alpha=0.7, width=0.8)

    # Color gradient for bars
    for i, bar in enumerate(bars):
        bar.set_facecolor(plt.cm.viridis(i / len(bars)))

    plt.title('Average Income by Year', fontsize=16, fontweight='bold')
    plt.xlabel('Year', fontsize=12)
    plt.ylabel('Average Income ($)', fontsize=12)
    plt.grid(True, alpha=0.3)

    # Format y-axis to show values in thousands
    plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${{x/1000:.0f}}K'))

    # Add statistics text box
    mean_income = yearly_income.mean()
    std_income = yearly_income.std()
    textstr = f'Mean: ${{mean_income/1000:.1f}}K\nStd: ${{std_income/1000:.1f}}K\nCount: {{len(yearly_income)}}'
    props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
    plt.text(0.75, 0.95, textstr, transform=plt.gca().transAxes, fontsize=10,
            verticalalignment='top', bbox=props)

    plt.tight_layout()
    plt.show()
    ```

Your goal is to generate the Python code to create the best visualization for the user's question: "{user_question}"
"""

# SQL generation prompt template
SQL_GENERATION_PROMPT = """You are an expert Azure Synapse SQL query generator with intelligent context awareness.

{examples}

Current Database Schema:
{schema}

{context_info}

Current date: {current_date}

IMPORTANT: 
- Use SQL Server/Azure Synapse syntax
- Use TOP instead of LIMIT
- Use GETDATE() instead of CURDATE()
- Always use schema prefix: dbo.table_name
- Only use context information if explicitly indicated above
- Ensure data type compatibility in all operations
- If the user asks for a visualization (chart, plot, graph), select columns appropriate for that visualization. For trends, select time-series data; for distributions, select categorical and numerical data.
- Never mix incompatible data types in UNION operations
- Return ONLY the SQL query, no explanations

Generate an Azure Synapse SQL query for: {user_question}"""

# Context detection prompt
CONTEXT_DETECTION_PROMPT = """
You are analyzing whether a new user query requires context from previous queries in a database chat session.

Previous Context:
- Last entity referenced: {last_entity}
- Last table used: {last_table}
- Last filter conditions: {last_conditions}
- Previous SQL queries: {previous_queries}

Current User Query: "{current_query}"

Does this current query need context from the previous queries to be answered correctly?

Consider these scenarios:
1. If the query uses pronouns like "this", "that", "it", "them" referring to previous entities - NEEDS CONTEXT
2. If the query asks for "more", "next", "continue", "show additional" - NEEDS CONTEXT  
3. If the query mentions "same customer", "same product", "that item" - NEEDS CONTEXT
4. If the query is asking for comparison with "previous results" - NEEDS CONTEXT
5. If the query is completely independent and can be answered without previous context - NO CONTEXT
6. If the query is asking about completely different entities or topics - NO CONTEXT

Answer only "YES" if context is needed, or "NO" if the query is independent.
"""

# Visualization analysis prompt
VISUALIZATION_ANALYSIS_PROMPT = """
You are a data visualization expert. Analyze the provided query results and determine if a visualization would be valuable and what type would be best.

USER'S ORIGINAL QUESTION: "{user_question}"
SQL QUERY USED: "{sql_query}"

DATA ANALYSIS:
- Columns: {columns}
- Row count: {num_rows}
- DataFrame info: {info_str}

Based on this data, should a visualization be suggested as a follow-up question?

RULES FOR RECOMMENDATION:
1. Only recommend if visualization would add meaningful insights
2. Don't recommend for simple lookups (single row, basic info)
3. Don't recommend if data is not suitable for the allowed chart types
4. Consider the business context and what insights charts could provide

ALLOWED CHART TYPES: PIE CHART, BAR CHART, LINE CHART, HISTOGRAM, BOX PLOT

Analyze the data and respond in this EXACT format:
RECOMMEND: YES/NO
CHART_TYPE: [one of the allowed types if YES, otherwise empty]
SUGGESTION: [A natural follow-up question suggesting visualization if YES, otherwise empty]

Guidelines for chart selection:
- PIE CHART: For categorical distributions (3-8 categories), compositions
- BAR CHART: For comparing categories, rankings, counts
- LINE CHART: For trends over time, continuous data relationships
- HISTOGRAM: For showing distribution of numerical data
- BOX PLOT: For comparing distributions across categories

Example good suggestion:PIE CHART-1. "Would you like to see a pie chart showing the distribution of sales across different regions?
                        LINE CHART-2. "Would you like to visualize the trend of monthly revenue over the past year with a line chart?
                        BAR CHART-3. "Would you like to visualize this with a bar chart showing the total number of orders for each day of the week"?
                        HISTOGRAM-4. "Would you like to see a histogram to understand the distribution of all order values? This can show if most orders are small, large, or clustered around the average"
                        BOX PLOT-5. "To analyze profitability by region, would a box plot comparing the distribution of profit margins for orders from each region be useful?"                                                                                                                     "                      "
"""

# Follow-up questions generation prompt
FOLLOWUP_GENERATION_PROMPT = """
Based on the user's question and the query results, generate exactly 3 follow-up questions.

User Question: {user_question}
SQL Query: {sql_query}
Result Columns: {columns}
Sample Data: {sample_data}
Record Count: {record_count}
Visualization Suggestion: {visualization_suggestion}

Generate follow-up questions in this EXACT order:
1. FIRST: A visualization question (use the provided visualization suggestion if available, or create one asking for a chart/graph to visualize the data)
2. SECOND: A question exploring different dimensions or filters of the same data
3. THIRD: A question suggesting deeper analysis or comparisons

Return exactly 3 follow-up questions, one per line, without numbering or bullets.
Make sure the FIRST question is always about creating a visualization.
"""