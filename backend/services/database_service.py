"""
Database Service for managing database operations
"""

from sqlalchemy import inspect, text
from database.connection import engine, init_db, Base
import logging

logger = logging.getLogger(__name__)


class DatabaseService:
    """Service for database management operations"""
    
    @staticmethod
    def check_tables_exist() -> bool:
        """Check if database tables exist"""
        try:
            inspector = inspect(engine)
            tables = inspector.get_table_names()
            return len(tables) > 0
        except Exception as e:
            logger.error(f"Failed to check tables: {e}")
            return False
    
    @staticmethod
    def initialize_tables(force: bool = False) -> bool:
        """
        Initialize database tables.
        
        Args:
            force: If True, drop existing tables first
            
        Returns:
            True if successful
        """
        try:
            if force:
                logger.warning("⚠️ Dropping all tables...")
                Base.metadata.drop_all(bind=engine)
            
            init_db()
            logger.info("✅ Database tables initialized successfully")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to initialize tables: {e}")
            return False
    
    @staticmethod
    def get_table_info() -> dict:
        """Get information about database tables"""
        try:
            inspector = inspect(engine)
            tables = inspector.get_table_names()
            
            info = {
                "table_count": len(tables),
                "tables": {}
            }
            
            for table_name in tables:
                columns = inspector.get_columns(table_name)
                info["tables"][table_name] = {
                    "columns": [col["name"] for col in columns],
                    "column_count": len(columns)
                }
            
            return info
        except Exception as e:
            logger.error(f"Failed to get table info: {e}")
            return {"error": str(e)}
    
    @staticmethod
    def test_connection() -> bool:
        """Test database connection"""
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("✅ Database connection test passed")
            return True
        except Exception as e:
            logger.error(f"❌ Database connection test failed: {e}")
            return False
    
    @staticmethod
    def ensure_initialized() -> bool:
        """
        Ensure database is initialized.
        Auto-creates tables if they don't exist.
        
        Returns:
            True if database is ready
        """
        try:
            # Test connection first
            if not DatabaseService.test_connection():
                logger.error("❌ Database connection failed")
                return False
            
            # Check if tables exist
            if not DatabaseService.check_tables_exist():
                logger.info("⚠️ No tables found - initializing database...")
                return DatabaseService.initialize_tables()
            else:
                logger.info("✅ Database tables already exist")
                return True
                
        except Exception as e:
            logger.error(f"❌ Database initialization check failed: {e}")
            return False


# Global instance
def get_database_service() -> DatabaseService:
    """Get database service instance"""
    return DatabaseService()
