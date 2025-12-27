"""
Database Setup Script
Creates all necessary tables and schema for the Lead Generation Agent
"""
import asyncio
from supabase import create_client
from app.core.config import settings
from app.core.logger import logger


async def setup_database():
    """Create all database tables and schema"""
    
    logger.info("Starting database setup...")
    
    # Initialize Supabase client
    supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
    
    # SQL commands to execute
    sql_commands = [
        # Create leads table if not exists
        """
        CREATE TABLE IF NOT EXISTS leads (
            id SERIAL PRIMARY KEY,
            source VARCHAR(50) NOT NULL,
            name VARCHAR(255),
            email VARCHAR(255),
            phone VARCHAR(50),
            company VARCHAR(255),
            message TEXT,
            score INTEGER DEFAULT 0,
            status VARCHAR(50) DEFAULT 'new',
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW(),
            email_subject TEXT,
            llm_confidence INTEGER,
            intent_analysis JSONB
        );
        """,
        
        # Add new columns to existing leads table (if they don't exist)
        """
        DO $$ 
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                          WHERE table_name='leads' AND column_name='email_subject') THEN
                ALTER TABLE leads ADD COLUMN email_subject TEXT;
            END IF;
            
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                          WHERE table_name='leads' AND column_name='llm_confidence') THEN
                ALTER TABLE leads ADD COLUMN llm_confidence INTEGER;
            END IF;
            
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                          WHERE table_name='leads' AND column_name='intent_analysis') THEN
                ALTER TABLE leads ADD COLUMN intent_analysis JSONB;
            END IF;
        END $$;
        """,
        
        # Create lead_events table
        """
        CREATE TABLE IF NOT EXISTS lead_events (
            id SERIAL PRIMARY KEY,
            lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
            event_type VARCHAR(100) NOT NULL,
            event_data JSONB,
            created_at TIMESTAMP DEFAULT NOW(),
            created_by VARCHAR(255)
        );
        """,
        
        # Create gmail_tokens table
        """
        CREATE TABLE IF NOT EXISTS gmail_tokens (
            user_id TEXT PRIMARY KEY,
            token TEXT NOT NULL,
            refresh_token TEXT,
            token_uri TEXT,
            client_id TEXT,
            client_secret TEXT,
            scopes TEXT[],
            expiry TIMESTAMP,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW()
        );
        """,
        
        # Create processed_emails table
        """
        CREATE TABLE IF NOT EXISTS processed_emails (
            id SERIAL PRIMARY KEY,
            email_hash TEXT UNIQUE NOT NULL,
            processed_at TIMESTAMP DEFAULT NOW()
        );
        """,
        
        # Create indexes for better performance
        """
        CREATE INDEX IF NOT EXISTS idx_leads_status ON leads(status);
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_leads_score ON leads(score DESC);
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_leads_created_at ON leads(created_at DESC);
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_lead_events_lead_id ON lead_events(lead_id);
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_lead_events_type ON lead_events(event_type);
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_processed_emails_hash ON processed_emails(email_hash);
        """,
    ]
    
    # Execute each SQL command
    for i, sql in enumerate(sql_commands, 1):
        try:
            logger.info(f"Executing SQL command {i}/{len(sql_commands)}...")
            result = supabase.rpc('exec_sql', {'query': sql}).execute()
            logger.info(f"✓ Command {i} executed successfully")
        except Exception as e:
            # Try alternative method using postgrest
            try:
                # For table creation, we'll use the Supabase REST API
                logger.warning(f"RPC method failed, trying direct execution: {str(e)}")
                logger.info(f"Please run this SQL manually in Supabase SQL Editor:\n{sql}")
            except Exception as e2:
                logger.error(f"✗ Command {i} failed: {str(e2)}")
                logger.error(f"SQL: {sql[:100]}...")
    
    logger.info("Database setup completed!")
    return True


async def test_database():
    """Test database connection and verify tables exist"""
    
    logger.info("Testing database connection...")
    
    supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
    
    # Test 1: Check if leads table exists and is accessible
    try:
        result = supabase.table('leads').select('*').limit(1).execute()
        logger.info(f"✓ Leads table accessible (found {len(result.data)} rows)")
    except Exception as e:
        logger.error(f"✗ Leads table test failed: {str(e)}")
        return False
    
    # Test 2: Check if lead_events table exists
    try:
        result = supabase.table('lead_events').select('*').limit(1).execute()
        logger.info(f"✓ Lead events table accessible (found {len(result.data)} rows)")
    except Exception as e:
        logger.error(f"✗ Lead events table test failed: {str(e)}")
        return False
    
    # Test 3: Check if gmail_tokens table exists
    try:
        result = supabase.table('gmail_tokens').select('*').limit(1).execute()
        logger.info(f"✓ Gmail tokens table accessible (found {len(result.data)} rows)")
    except Exception as e:
        logger.error(f"✗ Gmail tokens table test failed: {str(e)}")
        return False
    
    # Test 4: Check if processed_emails table exists
    try:
        result = supabase.table('processed_emails').select('*').limit(1).execute()
        logger.info(f"✓ Processed emails table accessible (found {len(result.data)} rows)")
    except Exception as e:
        logger.error(f"✗ Processed emails table test failed: {str(e)}")
        return False
    
    # Test 5: Create a test lead
    try:
        test_lead = {
            "source": "form",
            "name": "Test Lead",
            "email": "test@example.com",
            "company": "Test Company",
            "message": "This is a test lead",
            "score": 75,
            "status": "new",
            "email_subject": "Test Subject",
            "llm_confidence": 85,
            "intent_analysis": {
                "buying_intent": 75,
                "urgency": "high",
                "project_scale": "medium",
                "decision_maker": True,
                "confidence_score": 85,
                "key_signals": ["test signal"],
                "recommended_action": "schedule_demo"
            }
        }
        result = supabase.table('leads').insert(test_lead).execute()
        test_lead_id = result.data[0]['id']
        logger.info(f"✓ Test lead created successfully (ID: {test_lead_id})")
        
        # Test 6: Create a test event for the lead
        test_event = {
            "lead_id": test_lead_id,
            "event_type": "test_event",
            "event_data": {"test": "data"},
            "created_by": "setup_script"
        }
        result = supabase.table('lead_events').insert(test_event).execute()
        logger.info(f"✓ Test event created successfully")
        
        # Test 7: Verify new columns exist
        result = supabase.table('leads').select('email_subject,llm_confidence,intent_analysis').eq('id', test_lead_id).execute()
        if result.data:
            lead = result.data[0]
            if lead.get('email_subject') and lead.get('llm_confidence') and lead.get('intent_analysis'):
                logger.info(f"✓ New columns (email_subject, llm_confidence, intent_analysis) verified")
            else:
                logger.error(f"✗ New columns not properly set")
                return False
        
        # Clean up test data
        supabase.table('lead_events').delete().eq('lead_id', test_lead_id).execute()
        supabase.table('leads').delete().eq('id', test_lead_id).execute()
        logger.info(f"✓ Test data cleaned up")
        
    except Exception as e:
        logger.error(f"✗ Test lead creation failed: {str(e)}")
        return False
    
    logger.info("All database tests passed! ✓")
    return True


async def main():
    """Main execution function"""
    print("\n" + "="*60)
    print("Lead Generation Agent - Database Setup")
    print("="*60 + "\n")
    
    print(f"Supabase URL: {settings.SUPABASE_URL}")
    print(f"Service Key: {'*' * 20}{settings.SUPABASE_SERVICE_KEY[-10:]}\n")
    
    # Setup database
    print("\n--- Phase 1: Database Setup ---")
    await setup_database()
    
    # Test database
    print("\n--- Phase 2: Database Testing ---")
    success = await test_database()
    
    if success:
        print("\n" + "="*60)
        print("✓ Database setup and testing completed successfully!")
        print("="*60 + "\n")
    else:
        print("\n" + "="*60)
        print("✗ Database testing failed. Please check the errors above.")
        print("="*60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
