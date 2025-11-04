"""
Database Module
Equivalent to DM_Unit in C++ Builder
Handles all database connections and queries using SQLAlchemy
"""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
import logging
from typing import Optional, List, Dict, Any
from core.config_manager import get_config_manager

logger = logging.getLogger(__name__)


def fix_text_encoding(column_name: str) -> str:
    """
    Helper function to fix encoding for text columns
    Uses CONVERT(CONVERT(... USING binary) USING utf8mb4) to fix double-encoding
    
    Args:
        column_name: Column name or expression
        
    Returns:
        SQL expression with encoding fix
    """
    return f"CONVERT(CONVERT({column_name} USING binary) USING utf8mb4)"


class DatabaseManager:
    """
    Database Manager (equivalent to TDM class)
    Manages database connection and provides query methods
    """
    
    def __init__(self):
        """Initialize database connection"""
        self.engine = None
        self.Session = None
        self.session: Optional[Session] = None
        self._connect()
    
    def _connect(self):
        """Establish database connection"""
        try:
            config = get_config_manager().get_database_config()
            
            # Build connection string
            # Handle empty password correctly - SQLAlchemy needs None or empty string
            # When password is empty string, we omit it from connection string
            password = config['password']
            if not password or password == 'Def' or password.strip() == '':
                password_part = ""
            else:
                password_part = f":{password}"
            
            # For empty password, build connection string without password part
            # SQLAlchemy will handle None password correctly
            if not password or password.strip() == '':
                # No password - omit password from connection string
                connection_string = (
                    f"mysql+pymysql://{config['user']}"
                    f"@{config['host']}:{config['port']}/{config['database']}"
                    f"?charset=utf8mb4"
                )
                # Explicitly pass None as password via connect_args
                connect_args = {'password': None}
            else:
                connection_string = (
                    f"mysql+pymysql://{config['user']}:{password}"
                    f"@{config['host']}:{config['port']}/{config['database']}"
                    f"?charset=utf8mb4"
                )
                connect_args = {}
            
            logger.info(f"Connecting to database: {config['database']} on {config['host']}")
            
            # Add encoding parameters to connect_args for PyMySQL
            # This ensures proper UTF-8 encoding for all text data
            if 'connect_args' not in locals():
                connect_args = {}
            # Update connect_args with encoding settings
            connect_args.update({
                'charset': 'utf8mb4',
                'use_unicode': True,
                'init_command': "SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci"
            })
            
            self.engine = create_engine(
                connection_string,
                connect_args=connect_args,
                pool_pre_ping=True,
                pool_recycle=3600,
                echo=False
            )
            
            self.Session = sessionmaker(bind=self.engine)
            self.session = self.Session()
            
            # Test connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            
            logger.info("Database connection established successfully")
            
        except Exception as e:
            logger.error(f"Database connection failed: {str(e)}")
            raise ConnectionError(f"Ошибка подключения! Проверьте настройки в config.ini!\n{str(e)}")
    
    def get_session(self) -> Session:
        """
        Get database session (equivalent to DM->qr in C++)
        
        Returns:
            Database session object
        """
        if self.session is None:
            self.session = self.Session()
        return self.session
    
    def execute_query(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict]:
        """
        Execute SELECT query with parameters (SAFE - no SQL injection)
        Equivalent to DM->qr->SQL->Add() + DM->qr->Open()
        
        Args:
            query: SQL query string with :parameter placeholders
            parameters: Dictionary of parameter values
            
        Returns:
            List of dictionaries (rows)
        """
        try:
            session = self.get_session()
            if parameters is None:
                parameters = {}
            
            result = session.execute(text(query), parameters)
            
            # Convert result to list of dictionaries
            rows = []
            for row in result:
                row_dict = {}
                for key, value in row._mapping.items():
                    # Fix encoding issues if value is a string
                    if isinstance(value, str) and value:
                        # Check if string appears to be double-encoded UTF-8
                        # This happens when UTF-8 bytes are interpreted as another encoding
                        # Pattern: strings like "РЈРєСЂР°РёРЅР°" instead of "Украина"
                        # These contain Cyrillic-looking characters that are actually wrong
                        try:
                            # Method: Check if string can be re-encoded/re-decoded
                            # If it's double-encoded, we need to decode it properly
                            # The issue: UTF-8 bytes were read as latin1, creating broken UTF-8 string
                            # Solution: Convert to bytes using wrong encoding, then decode correctly
                            
                            # Check if this looks like double-encoded string (contains broken Cyrillic)
                            # Pattern: Р, С, Р° etc. are typical of this issue
                            if any(char in value for char in ['Р', 'С', 'Р°', 'Рє', 'Рё', 'РЅ']):
                                # Try to fix: first encode as cp1252/latin1 (if possible), then decode as UTF-8
                                # But if chars are already outside latin1 range, we need another approach
                                
                                # Alternative: Use binary conversion via SQL or fix at source
                                # For now, try to detect and fix common cases
                                try:
                                    # Try UTF-8 -> bytes (as if it was wrongly read) -> correct decode
                                    # This is tricky because the string is already a Unicode string
                                    # We need to get back to the original bytes
                                    
                                    # If the string contains characters in the range that suggests double encoding:
                                    # These are UTF-8 byte sequences that were interpreted wrong
                                    # We'll fix this by using SQL CONVERT in queries or handling here
                                    
                                    # For now, leave as-is and fix in SQL query
                                    row_dict[key] = value
                                except (ValueError, TypeError, AttributeError):
                                    row_dict[key] = value
                            else:
                                row_dict[key] = value
                        except Exception:
                            row_dict[key] = value
                    else:
                        row_dict[key] = value
                rows.append(row_dict)
            
            return rows
            
        except SQLAlchemyError as e:
            logger.error(f"Query execution failed: {str(e)}\nQuery: {query}\nParameters: {parameters}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in execute_query: {str(e)}")
            raise
    
    def execute_non_query(self, query: str, parameters: Optional[Dict[str, Any]] = None):
        """
        Execute INSERT, UPDATE, DELETE queries (equivalent to ExecSQL)
        
        Args:
            query: SQL query string with :parameter placeholders
            parameters: Dictionary of parameter values
        """
        try:
            session = self.get_session()
            if parameters is None:
                parameters = {}
            
            session.execute(text(query), parameters)
            session.commit()
            logger.info(f"Query executed successfully: {query[:100]}")
            
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Non-query execution failed: {str(e)}\nQuery: {query}\nParameters: {parameters}")
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Unexpected error in execute_non_query: {str(e)}")
            raise
    
    def get_min_max(self, table: str, column: str, where_clause: str = "", 
                   where_params: Optional[Dict] = None) -> Dict[str, float]:
        """
        Get min and max values for a column
        Equivalent to: select min(column) as minv, max(column) as maxv
        
        Args:
            table: Table name
            column: Column name
            where_clause: Optional WHERE clause (with :parameters)
            where_params: Parameters for WHERE clause
            
        Returns:
            Dictionary with 'minv' and 'maxv' keys
        """
        query = f"SELECT MIN({column}) as minv, MAX({column}) as maxv FROM {table}"
        if where_clause:
            query += " WHERE " + where_clause
        
        if where_params is None:
            where_params = {}
        
        result = self.execute_query(query, where_params)
        if result and len(result) > 0:
            return result[0]
        return {'minv': 0.0, 'maxv': 100.0}
    
    def close(self):
        """Close database connection"""
        if self.session:
            self.session.close()
            self.session = None
        if self.engine:
            self.engine.dispose()
            self.engine = None
        logger.info("Database connection closed")
    
    def __del__(self):
        """Destructor - ensure connection is closed"""
        self.close()


# Global database manager instance (equivalent to global DM in C++)
_database_manager = None


def get_database_manager() -> DatabaseManager:
    """
    Get global database manager instance (equivalent to DM global variable)
    
    Returns:
        DatabaseManager instance
    """
    global _database_manager
    if _database_manager is None:
        _database_manager = DatabaseManager()
    return _database_manager


def close_database():
    """Close global database connection"""
    global _database_manager
    if _database_manager:
        _database_manager.close()
        _database_manager = None

