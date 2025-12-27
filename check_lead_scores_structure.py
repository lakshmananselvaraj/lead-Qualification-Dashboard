"""
Check the structure of lead_scores table
"""
import os
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

def check_lead_scores():
    supabase = create_client(
        os.getenv("SUPABASE_URL"),
        os.getenv("SUPABASE_SERVICE_KEY")
    )
    
    print("\n=== Checking lead_scores table structure ===\n")
    
    try:
        # Get one row to see columns
        response = supabase.table('lead_scores').select("*").limit(1).execute()
        
        if response.data:
            print(f"✓ Table 'lead_scores' exists with columns:")
            for key in response.data[0].keys():
                print(f"  - {key}")
        else:
            print("✓ Table 'lead_scores' exists but is empty")
            # Try to get structure differently
            print("\nAttempting to get all data (first 5 rows):")
            response = supabase.table('lead_scores').select("*").limit(5).execute()
            print(response)
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print("\n")

if __name__ == "__main__":
    check_lead_scores()
