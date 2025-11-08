import logging
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

logger = logging.getLogger(__name__)


class DatabaseManager:
    """MongoDB database connection manager."""
    
    def __init__(self):
        self.client = None
        self.database = None
    
    async def connect_to_mongo(self):
        """Create database connection."""
        self.client = AsyncIOMotorClient(settings.MONGO_URL)
        self.database = self.client[settings.DB_NAME]
        
        # Setup indexes after connection
        await self.setup_indexes()
    
    async def close_mongo_connection(self):
        """Close database connection."""
        if self.client:
            self.client.close()
    
    async def setup_indexes(self):
        """Setup database indexes for optimal performance."""
        try:
            # HTTP Request Logs indexes
            await self.setup_http_request_logs_indexes()
            logger.info("Database indexes setup completed")
        except Exception as e:
            logger.error(f"Failed to setup database indexes: {e}")
    
    async def setup_http_request_logs_indexes(self):
        """Setup indexes for http_request_logs collection."""
        collection = self.database.http_request_logs
        
        # Index on created_at for cleanup queries
        await collection.create_index("created_at")
        
        # Index on user_id for user-specific queries
        await collection.create_index("user_id")
        
        # Index on route for route-specific queries
        await collection.create_index("route")
        
        # TTL index for automatic cleanup (7 days retention)
        ttl_seconds = settings.HTTP_LOG_RETENTION_DAYS * 24 * 60 * 60
        await collection.create_index(
            "created_at", 
            expireAfterSeconds=ttl_seconds
        )
        
        logger.info(f"HTTP request logs indexes created with {settings.HTTP_LOG_RETENTION_DAYS} days TTL")


# Global database instance
database = DatabaseManager()


# Dependency to get database
async def get_database():
    """Get database dependency for FastAPI dependency injection."""
    return database.database 