"""
Update Supabase credentials in .env file
Run this script to update your .env with new Supabase credentials
"""
import os

def update_env_credentials():
    print("""
╔══════════════════════════════════════════════════════════════╗
║         UPDATE SUPABASE CREDENTIALS                          ║
╚══════════════════════════════════════════════════════════════╝

Follow these steps to get your credentials:

1. Go to: https://supabase.com/dashboard
2. Click on YOUR NEW PROJECT
3. Click ⚙️ Settings (bottom left)
4. Click 'API' in the settings menu
5. Copy the credentials below:

""")
    
    print("Enter your NEW Supabase credentials:\n")
    
    # Get new credentials
    new_url = input("Project URL (e.g., https://xxxxx.supabase.co): ").strip()
    new_anon_key = input("\nanon public key (starts with eyJ...): ").strip()
    new_service_key = input("\nservice_role key (starts with eyJ...): ").strip()
    
    if not new_url or not new_anon_key or not new_service_key:
        print("\n❌ Error: All credentials are required!")
        return
    
    # Validate URL format
    if not new_url.startswith("https://") or not ".supabase.co" in new_url:
        print("\n❌ Error: Invalid URL format. Should be like: https://xxxxx.supabase.co")
        return
    
    # Read current .env file
    env_path = ".env"
    if not os.path.exists(env_path):
        print(f"\n❌ Error: {env_path} file not found!")
        return
    
    with open(env_path, 'r') as f:
        content = f.read()
    
    # Replace old credentials with new ones
    lines = content.split('\n')
    updated_lines = []
    
    for line in lines:
        if line.startswith('SUPABASE_URL='):
            updated_lines.append(f'SUPABASE_URL={new_url}')
        elif line.startswith('SUPABASE_KEY='):
            updated_lines.append(f'SUPABASE_KEY={new_anon_key}')
        elif line.startswith('SUPABASE_SERVICE_KEY='):
            updated_lines.append(f'SUPABASE_SERVICE_KEY={new_service_key}')
        else:
            updated_lines.append(line)
    
    # Write updated content
    with open(env_path, 'w') as f:
        f.write('\n'.join(updated_lines))
    
    print("\n✅ Credentials updated successfully in .env file!")
    print("\n" + "="*60)
    print("NEXT STEPS:")
    print("="*60)
    print("\n1. Set up database tables in your NEW Supabase:")
    print("   - Open: https://supabase.com/dashboard")
    print("   - Click your project → SQL Editor")
    print("   - Copy contents from 'database_setup_final.sql'")
    print("   - Paste and click RUN")
    print("\n2. Test the connection:")
    print("   py -3.11 verify_database.py")
    print("\n3. Start the backend:")
    print("   py -3.11 -m uvicorn app.main:app --reload")
    print("\n")

if __name__ == "__main__":
    update_env_credentials()
