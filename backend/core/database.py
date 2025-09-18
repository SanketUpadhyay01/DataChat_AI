"""
DataChat AI - Database Connection Management
YASH Technologies - Intelligent Data Analytics Platform
"""
import pyodbc
import pandas as pd
import logging
from typing import Optional
from functools import lru_cache

from .config import settings

logger = logging.getLogger(__name__)


class SynapseConnectionManager:
    """Singleton connection manager for Azure Synapse."""

    _instance: Optional['SynapseConnectionManager'] = None
    _connection: Optional[pyodbc.Connection] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SynapseConnectionManager, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.config = settings.synapse_config
            self.connection_string = self._build_connection_string()
            self.initialized = True
            self._ensure_connection()
            logger.info("SynapseConnectionManager initialized")

    def _build_connection_string(self) -> str:
        """Build Azure Synapse connection string."""
        conn_str = f"""
        Driver={self.config['driver']};
        Server={self.config['server']};
        Database={self.config['database']};
        Authentication={self.config['authentication']};
        UID={self.config['client_id']};
        PWD={self.config['client_secret']};
        Encrypt=yes;
        TrustServerCertificate=no;
        TenantId={self.config['tenant_id']};
        """
        logger.info("Azure Synapse connection string built")
        return conn_str

    def _ensure_connection(self):
        """Ensure connection is active, reconnect if needed."""
        try:
            if self._connection is None:
                self._connection = pyodbc.connect(self.connection_string)
                logger.info("Connected to Azure Synapse successfully")
            else:
                # Test the connection
                cursor = self._connection.cursor()
                cursor.execute("SELECT 1")
                cursor.close()
                logger.debug("Connection test successful")
        except Exception as e:
            logger.warning(f"Connection lost, attempting reconnection: {e}")
            try:
                self._connection = pyodbc.connect(self.connection_string)
                logger.info("Reconnected to Azure Synapse successfully")
            except Exception as reconnect_error:
                logger.error(f"Failed to reconnect to Azure Synapse: {reconnect_error}")
                self._connection = None
                raise

    def get_connection(self) -> pyodbc.Connection:
        """Get active connection, ensuring it's valid."""
        self._ensure_connection()
        return self._connection

    def execute_query(self, query: str) -> pd.DataFrame:
        """Execute SQL query and return DataFrame using pyodbc cursor."""
        try:
            logger.info(f"Executing query: {query[:100]}...")
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query)
            columns = [column[0] for column in cursor.description]
            rows = cursor.fetchall()
            result = pd.DataFrame.from_records(rows, columns=columns)
            cursor.close()
            logger.info(f"Query executed successfully. Returned {len(result)} rows")
            return result
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            # Try to reconnect and execute once more
            try:
                self._connection = None
                conn = self.get_connection()
                cursor = conn.cursor()
                cursor.execute(query)
                columns = [column[0] for column in cursor.description]
                rows = cursor.fetchall()
                result = pd.DataFrame.from_records(rows, columns=columns)
                cursor.close()
                logger.info(f"Query executed successfully after reconnection. Returned {len(result)} rows")
                return result
            except Exception as retry_error:
                logger.error(f"Query failed even after reconnection: {retry_error}")
                raise Exception(f"Database query failed: {str(retry_error)}")

    @lru_cache(maxsize=1)
    def get_schema_info(self) -> str:
        """Get comprehensive database schema information with caching."""
        try:
            logger.info("Retrieving database schema information")
            schema_info = []
            conn = self.get_connection()
            cursor = conn.cursor()

            # Get table information
            tables = ['sales_data', 'customer_data', 'sapproduct']

            for table in tables:
                try:
                    schema_info.append(f"\nTable: dbo.{table}")

                    # Get column information
                    cursor.execute(f"""
                        SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
                        FROM INFORMATION_SCHEMA.COLUMNS
                        WHERE TABLE_NAME = '{table}' AND TABLE_SCHEMA = 'dbo'
                        ORDER BY ORDINAL_POSITION
                    """)

                    columns = cursor.fetchall()
                    for col in columns:
                        schema_info.append(f"  - {col[0]} ({col[1]}, Nullable: {col[2]})")

                    # Get sample data
                    cursor.execute(f"SELECT TOP 3 * FROM dbo.{table}")
                    sample_data = cursor.fetchall()
                    column_names = [description[0] for description in cursor.description]

                    schema_info.append("  Sample data:")
                    for row in sample_data:
                        row_dict = dict(zip(column_names, row))
                        schema_info.append(f"    {row_dict}")

                except Exception as table_error:
                    logger.error(f"Error accessing table {table}: {table_error}")
                    schema_info.append(f"  Error accessing table {table}: {table_error}")

            logger.info("Database schema information retrieved successfully")
            return '\n'.join(schema_info)

        except Exception as e:
            logger.error(f"Failed to get schema info: {e}")
            return f"Error retrieving schema: {e}"

    def test_connection(self) -> dict:
        """Test database connection and return status."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1 as test")
            result = cursor.fetchone()
            cursor.close()
            
            return {
                "status": "connected",
                "message": "Database connection successful",
                "test_result": result[0] if result else None
            }
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return {
                "status": "disconnected",
                "message": f"Database connection failed: {str(e)}",
                "test_result": None
            }