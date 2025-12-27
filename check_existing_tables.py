"""
Check existing tables in Supabase
"""
import os
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

def check_tables():
    supabase = create_client(
        os.getenv("SUPABASE_URL"),
        os.getenv("SUPABASE_SERVICE_KEY")
    )
    
    print("\n=== Checking existing tables ===\n")
    
    # Check if leads table exists (might be named differently)
    tables_to_check = ['leads', 'lead_scores', 'lead_events', 'gmail_tokens', 'processed_emails']
    
    for table_name in tables_to_check:
        try:
            response = supabase.table(table_name).select("*").limit(1).execute()
            print(f"✓ Table '{table_name}' exists")
            if response.data:
                print(f"  - Has {len(response.data)} row(s)")
                print(f"  - Columns: {list(response.data[0].keys())}")
        except Exception as e:
            print(f"✗ Table '{table_name}' does not exist or is not accessible")
            if 'lead_scores' in str(e) and table_name == 'leads':
                print("  - Hint: There might be a table named 'lead_scores' instead")
    
    print("\n")

if __name__ == "__main__":
    check_tables()
