"""
Setup script for Gemini API configuration
"""

import os
import sys

def setup_gemini_api():
    """Interactive setup for Gemini API key"""
    print("\n" + "="*70)
    print("🤖 GEMINI API SETUP FOR AI CHATBOT")
    print("="*70)
    
    print("\nThis setup will help you configure the Gemini API for the chatbot.\n")
    
    print("Step 1: Get your API Key")
    print("-" * 70)
    print("1. Visit: https://makersuite.google.com/app/apikey")
    print("2. Sign in with your Google account")
    print("3. Click 'Create API Key' or copy your existing key")
    print("4. Come back and paste it below\n")
    
    api_key = input("Enter your Gemini API Key (or press Enter to skip): ").strip()
    
    if not api_key:
        print("\n⚠️  Skipped. You can set it later manually.")
        print_manual_setup()
        return
    
    # Verify the key format (basic check)
    if len(api_key) < 20:
        print("\n⚠️  API key seems too short. Please verify and try again.")
        return
    
    # Set environment variable
    try:
        os.environ['GEMINI_API_KEY'] = api_key
        
        # Try to save to .env file
        env_file = '.env'
        with open(env_file, 'w') as f:
            f.write(f"GEMINI_API_KEY={api_key}\n")
        
        print("\n" + "="*70)
        print("✅ SUCCESS!")
        print("="*70)
        print("\n✓ API Key configured successfully!")
        print(f"✓ Saved to: {env_file}")
        print("\nYou can now use the AI Chatbot with full Gemini support.")
        print("Restart the application to activate the chatbot.\n")
        
    except Exception as e:
        print(f"\n❌ Error saving configuration: {e}")
        print("\nManual setup:")
        print_manual_setup()

def print_manual_setup():
    """Print manual setup instructions"""
    print("\n" + "-"*70)
    print("MANUAL SETUP (Windows)")
    print("-"*70)
    print("\nOption 1: PowerShell")
    print("  $env:GEMINI_API_KEY = 'your-api-key-here'")
    print("  C:/Python314/python.exe app.py")
    
    print("\nOption 2: Command Prompt")
    print("  set GEMINI_API_KEY=your-api-key-here")
    print("  python app.py")
    
    print("\nOption 3: Create .env file")
    print("  Create a file named '.env' in the current directory")
    print("  Add this line: GEMINI_API_KEY=your-api-key-here")
    print("  Save and restart the application")
    
    print("\n" + "-"*70 + "\n")

if __name__ == '__main__':
    setup_gemini_api()
