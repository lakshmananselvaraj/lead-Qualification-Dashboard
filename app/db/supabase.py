from supabase import create_client, Client
from app.core.config import settings
from app.core.logger import logger

supabase: Client = None


async def init_db():
    global supabase
    try:
        supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
        logger.info("Supabase client initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Supabase client: {str(e)}")
        raise


def get_supabase() -> Client:
    if supabase is None:
        raise RuntimeError("Supabase client not initialized")
    return supabase

