"""
DataChat AI - Main Entry Point
YASH Technologies - Intelligent Data Analytics Platform
"""
import subprocess
import sys
import os
import threading
import time
import webbrowser
from pathlib import Path

def start_backend():
    """Start FastAPI backend server"""
    print("🚀 Starting FastAPI backend...")
    backend_path = Path(__file__).parent / "backend"
    os.chdir(backend_path)
    subprocess.run([sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"])

def start_frontend():
    """Start Streamlit frontend"""
    time.sleep(3)  # Wait for backend to start
    print("🎨 Starting Streamlit frontend...")
    frontend_path = Path(__file__).parent / "frontend"
    os.chdir(frontend_path)
    subprocess.run([sys.executable, "-m", "streamlit", "run", "main.py", "--server.port", "8504"])

def main():
    """Main entry point - starts both backend and frontend"""
    print("=" * 60)
    print("🤖 DataChat AI - YASH Technologies")
    print("🏢 Enterprise Data Analytics Platform")
    print("=" * 60)
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    # Start frontend in main thread
    start_frontend()

if __name__ == "__main__":
    main()