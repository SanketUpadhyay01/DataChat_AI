"""
DataChat AI - CSS Styling and Theme Components
YASH Technologies - Intelligent Data Analytics Platform
"""
import streamlit as st


def load_professional_css():
    """Load professional CSS styling for the application."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    
    .stApp {
        background-color: #ffffff;
    }
    
    /* Header without logo */
    .app-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        color: white;
        padding: 1.5rem 2rem;
        border-radius: 0 0 20px 20px;
        margin: -1rem -1rem 2rem -1rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    
    .header-content {
        display: flex;
        align-items: center;
        gap: 2rem;
    }
    
    .app-title {
        display: flex;
        flex-direction: column;
    }
    
    .app-title h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 600;
        color: white;
    }
    
    .app-title p {
        margin: 0.3rem 0 0 0;
        font-size: 1rem;
        opacity: 0.95;
        font-weight: 300;
    }
    
    .bot-name {
        background: rgba(255, 255, 255, 0.2);
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 500;
        font-size: 0.9rem;
    }
    
    /* Sidebar logo */
    .sidebar-logo {
        background: white;
        padding: 1rem;
        border-radius: 12px;
        display: flex;
        justify-content: center;
        align-items: center;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
    }
    
    .sidebar-logo img {
        max-height: 50px;
        max-width: 150px;
        object-fit: contain;
    }
    
    .sidebar-logo-text {
        color: #1e3a8a;
        font-size: 1.2rem;
        font-weight: 600;
    }
    
    /* Welcome message */
    .welcome-message {
        background: linear-gradient(135deg, #f3f4f6 0%, #e5e7eb 100%);
        border-radius: 12px;
        padding: 2rem;
        margin: 2rem auto;
        max-width: 800px;
        text-align: center;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
    }
    
    .welcome-title {
        font-size: 1.5rem;
        font-weight: 600;
        color: #1e3a8a;
        margin-bottom: 1rem;
    }
    
    .welcome-text {
        color: #4b5563;
        font-size: 1rem;
        line-height: 1.6;
    }
    
    /* Follow-up questions */
    .followup-container {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .followup-title {
        font-weight: 600;
        color: #3b82f6;
        margin-bottom: 0.5rem;
        font-size: 0.9rem;
    }
    
    .followup-question {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 6px;
        padding: 0.75rem;
        margin: 0.5rem 0;
        cursor: pointer;
        transition: all 0.2s ease;
        font-size: 0.9rem;
    }
    
    .followup-question:hover {
        background: #f1f5f9;
        border-color: #3b82f6;
        transform: translateY(-1px);
    }
    
    /* Message containers */
    .chat-container {
        max-width: 1200px;
        margin: 0 auto;
        padding: 1rem;
    }
    
    .user-message {
        background-color: white;
        color: black;
        padding: 1rem 1.5rem;
        border-radius: 18px 18px 4px 18px;
        margin: 1rem 0 1rem auto;
        max-width: 70%;
        width: fit-content;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
        border: 1px solid #e5e7eb;
    }
    
    .bot-message {
        background-color: white;
        color: black;
        padding: 1rem 1.5rem;
        border-radius: 18px 18px 18px 4px;
        margin: 1rem auto 1rem 0;
        max-width: 80%;
        width: fit-content;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
        border-left: 4px solid #3b82f6;
    }
    
    .bot-label {
        color: #3b82f6;
        font-weight: 600;
        font-size: 0.85rem;
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* SQL Query display */
    .sql-container {
        background: #f3f4f6;
        border: 1px solid #d1d5db;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
        font-family: 'Courier New', monospace;
        font-size: 0.9rem;
    }
    
    /* Data table */
    .dataframe {
        border: 1px solid #e5e7eb !important;
        border-radius: 8px !important;
        overflow: hidden !important;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #f9fafb;
    }
    
    /* Session items */
    .session-item {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 0.8rem;
        margin-bottom: 0.5rem;
        cursor: pointer;
        transition: all 0.2s ease;
    }
    
    .session-item:hover {
        background: #f3f4f6;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    .session-item.active {
        background: #dbeafe;
        border-color: #3b82f6;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #3b82f6 0%, #1e3a8a 100%);
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
    }
    
    /* Delete button styling */
    .delete-button {
        background: #ef4444 !important;
    }
    
    .delete-button:hover {
        background: #dc2626 !important;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #9ca3af;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #6b7280;
    }
    
    /* Error and warning messages */
    .stAlert {
        border-radius: 8px;
        border: none;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background-color: #f8fafc;
        border-radius: 8px;
        border: 1px solid #e2e8f0;
    }
    
    /* Chart container */
    .stPlotlyChart {
        background: white;
        border-radius: 8px;
        border: 1px solid #e2e8f0;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    /* Input styling */
    .stChatInput {
        border-radius: 12px;
        border: 2px solid #e2e8f0;
        background: white;
    }
    
    .stChatInput:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    }
    
    /* Download button */
    .stDownloadButton > button {
        background: #10b981;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }
    
    .stDownloadButton > button:hover {
        background: #059669;
        transform: translateY(-1px);
    }
    
    /* Spinner overlay */
    .stSpinner {
        border-color: #3b82f6;
    }
    
    /* Status indicators */
    .status-connected {
        color: #10b981;
        font-weight: 600;
    }
    
    .status-disconnected {
        color: #ef4444;
        font-weight: 600;
    }
    
    .status-checking {
        color: #f59e0b;
        font-weight: 600;
    }
    
    /* Mobile responsiveness */
    @media (max-width: 768px) {
        .app-header {
            padding: 1rem;
            margin: -1rem -1rem 1rem -1rem;
        }
        
        .app-title h1 {
            font-size: 1.5rem;
        }
        
        .welcome-message {
            padding: 1.5rem;
            margin: 1rem auto;
        }
        
        .user-message, .bot-message {
            max-width: 90%;
            padding: 0.8rem 1rem;
        }
        
        .sidebar-logo {
            padding: 0.8rem;
        }
    }
    
    /* Animation for smooth transitions */
    .chat-message-enter {
        animation: fadeInUp 0.3s ease-out;
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* Loading states */
    .loading-dots::after {
        content: '';
        animation: loading-dots 1.5s infinite;
    }
    
    @keyframes loading-dots {
        0%, 20% { content: '.'; }
        40% { content: '..'; }
        60%, 100% { content: '...'; }
    }
    </style>
    """, unsafe_allow_html=True)