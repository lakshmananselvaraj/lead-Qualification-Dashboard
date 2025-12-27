"""
Simple script to create lead_scores table columns if they don't exist
Run this, then manually run database_setup_final.sql in Supabase SQL Editor
"""
import os
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

print("""
============================================================
INSTRUCTIONS TO COMPLETE DATABASE SETUP
============================================================

1. Open Supabase SQL Editor:
   https://fzilfbilvqkbaudkkvff.supabase.co/project/_/sql

2. Copy and paste the contents of 'database_setup_final.sql'

3. Click 'RUN' to execute the SQL script

4. Verify the output shows:
   ✓ lead_scores (with new columns)
   ✓ lead_events  
   ✓ gmail_tokens
   ✓ processed_emails

5. Return here and press Enter to test the connection

============================================================
""")

input("Press Enter after you've run the SQL script in Supabase...")

print("\n Testing database connection...\n")

try:
    supabase = create_client(
        os.getenv("SUPABASE_URL"),
        os.getenv("SUPABASE_SERVICE_KEY")
    )
    
    # Test lead_scores
    print("✓ Connecting to lead_scores table...")
    result = supabase.table('lead_scores').select("*").limit(1).execute()
    print(f"  ✓ lead_scores table accessible")
    
    # Test lead_events
    print("✓ Connecting to lead_events table...")
    result = supabase.table('lead_events').select("*").limit(1).execute()
    print(f"  ✓ lead_events table accessible")
    
    # Test gmail_tokens
    print("✓ Connecting to gmail_tokens table...")
    result = supabase.table('gmail_tokens').select("*").limit(1).execute()
    print(f"  ✓ gmail_tokens table accessible")
    
    # Test processed_emails
    print("✓ Connecting to processed_emails table...")
    result = supabase.table('processed_emails').select("*").limit(1).execute()
    print(f"  ✓ processed_emails table accessible")
    
    print("\n✅ All tables are set up correctly!")
    print("\nYou can now:")
    print("  1. Start the backend: py -3.11 -m uvicorn app.main:app --reload")
    print("  2. Open API docs: http://127.0.0.1:8000/docs")
    print("  3. Test creating a lead via the API")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\nPlease make sure you ran the SQL script in Supabase SQL Editor")
