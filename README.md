# DataChat AI - Enterprise Data Analytics Platform

**YASH Technologies** - Intelligent Data Analytics Platform

A modular, enterprise-level application that transforms natural language into actionable insights from Azure Synapse databases using FastAPI backend and Streamlit frontend.

## 🏗️ Architecture

```
DataChat AI
├── FastAPI Backend (Port 8000)
│   ├── Context-Aware AI Agent (LangGraph + Azure OpenAI)
│   ├── Azure Synapse Integration
│   ├── Session Management
│   └── RESTful API
└── Streamlit Frontend (Port 8501)
    ├── Professional UI Components
    ├── Real-time Chat Interface
    ├── Data Visualization
    └── Session Management
```

## 🚀 Features

- **Natural Language to SQL**: Convert business questions to Azure Synapse T-SQL
- **Context-Aware Conversations**: Intelligent follow-up and reference handling
- **Automated Visualizations**: Smart chart generation (Bar, Line, Pie, Histogram, Box Plot)
- **Session Management**: Persistent chat sessions with history
- **Professional UI**: Corporate-level design with YASH Technologies branding
- **Real-time Analytics**: Live data insights and automated reporting
- **Export Capabilities**: Download results as CSV and chat history

## 📋 Prerequisites

- Python 3.8+
- Azure Synapse Analytics access
- Azure OpenAI access
- ODBC Driver 17 for SQL Server

## 🛠️ Installation

### 1. Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd datachat-ai

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the root directory with your configuration:

```bash
# Copy the .env template and fill in your values
cp .env.example .env
```

Update the `.env` file with your actual credentials:
- Azure OpenAI credentials
- Azure Synapse connection details
- Application settings

### 3. Database Setup

Ensure your Azure Synapse database contains the required tables:
- `sales_data`
- `customer_data`
- `sapproduct`

## 🚀 Running the Application

### Development Mode (Both servers)
```bash
python app.py dev
```

### Production Mode (Separate servers)

**Terminal 1 - Backend:**
```bash
python app.py backend
```

**Terminal 2 - Frontend:**
```bash
python app.py frontend
```

### Individual Components

**Backend only:**
```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

**Frontend only:**
```bash
streamlit run frontend/main.py --server.port 8501
```

## 📁 Project Structure

```
datachat-ai/
├── app.py                          # Main entry point
├── .env                           # Environment variables
├── requirements.txt               # Dependencies
├── README.md                      # This file
├── backend/                       # FastAPI Backend
│   ├── main.py                    # FastAPI app
│   ├── core/
│   │   ├── config.py              # Configuration
│   │   ├── database.py            # Database connection
│   │   └── prompts.py             # AI prompts
│   ├── models/
│   │   └── schemas.py             # Pydantic models
│   ├── services/
│   │   ├── agent_service.py       # AI agent
│   │   └── session_service.py     # Session management
│   └── api/
│       └── routes.py              # API endpoints
└── frontend/                      # Streamlit Frontend
    ├── main.py                    # Streamlit app
    ├── components/
    │   ├── chat.py                # Chat components
    │   ├── sidebar.py             # Sidebar components
    │   └── styling.py             # CSS styling
    └── utils/
        └── helpers.py             # Helper functions
```

## 🔌 API Endpoints

### Health & Status
- `GET /` - Root endpoint
- `GET /ping` - Health check
- `GET /api/v1/health` - Detailed health check
- `GET /api/v1/database/status` - Database status

### Query Processing
- `POST /api/v1/query` - Process natural language query

### Session Management
- `POST /api/v1/sessions` - Create new session
- `GET /api/v1/sessions` - List all sessions
- `GET /api/v1/sessions/{id}/history` - Get session history
- `DELETE /api/v1/sessions/{id}` - Delete session
- `POST /api/v1/sessions/{id}/reset-context` - Reset context

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint URL | Required |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI API key | Required |
| `SYNAPSE_SERVER` | Azure Synapse server | Required |
| `SYNAPSE_DATABASE` | Database name | Required |
| `FASTAPI_HOST` | Backend host | 127.0.0.1 |
| `FASTAPI_PORT` | Backend port | 8000 |
| `STREAMLIT_PORT` | Frontend port | 8501 |
| `LOG_LEVEL` | Logging level | INFO |

### Database Tables

The application expects these tables in your Azure Synapse database:

1. **sales_data** - Sales transaction data
2. **customer_data** - Customer information
3. **sapproduct** - Product catalog

## 🎯 Usage Examples

### Basic Queries
```
"Show me sales data for last month"
"Which customers have the highest orders?"
"What are the top selling products?"
```

### Advanced Analytics
```
"Create a chart showing sales trends by quarter"
"Compare revenue between different regions"
"Show customer segmentation analysis"
```

### Contextual Conversations
```
User: "Show me sales for Product A"
Bot: [Returns data]
User: "What about last year?"  # References previous context
User: "Show me more results"   # Pagination
```

## 🐛 Troubleshooting

### Common Issues

1. **Backend Connection Error**
   - Ensure backend is running on port 8000
   - Check firewall settings
   - Verify `.env` configuration

2. **Database Connection Issues**
   - Verify Azure Synapse credentials
   - Check network connectivity
   - Ensure ODBC driver is installed

3. **Azure OpenAI Errors**
   - Verify API key and endpoint
   - Check quota and rate limits
   - Ensure correct deployment name

### Logs

- Backend logs: `datachat_backend.log`
- Frontend logs: Console output
- Session data: `datachat_sessions.db`

## 🔐 Security

- Environment variables for sensitive data
- Input validation and sanitization
- SQL injection protection
- CORS configuration for production
- Session isolation and management

## 🚀 Deployment

### Production Considerations

1. **Environment Variables**: Use secure environment variable management
2. **Database**: Configure connection pooling and retry logic
3. **Logging**: Implement centralized logging
4. **Monitoring**: Add health checks and metrics
5. **Scaling**: Consider horizontal scaling for multiple users

### Docker Deployment (Optional)

Create `Dockerfile` for containerized deployment:

```dockerfile
# Backend Dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📄 License

This project is proprietary software of YASH Technologies.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Contact YASH Technologies support team
- Check the troubleshooting section above

## 🔄 Version History

- **v1.0.0** - Initial modular release with FastAPI + Streamlit architecture
- Enterprise-level features and professional UI
- Full Azure Synapse integration
- Context-aware conversations and smart charting

---

**Built with ❤️ by YASH Technologies**