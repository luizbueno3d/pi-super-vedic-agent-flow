"""
Test ChatGPT OAuth Integration

Run this script to test the OAuth authentication flow:
1. Opens browser to ChatGPT login
2. User authenticates with ChatGPT Plus/Pro
3. Gets access to GPT-5.x models
"""

import asyncio
import sys
import os

# Add the backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.auth.chatgpt_oauth import chatgpt_client, AVAILABLE_MODELS
from backend.auth.callback_server import oauth_server


async def test_oauth_flow():
    """Test the OAuth authentication flow."""
    print("=" * 60)
    print("ChatGPT OAuth Authentication Test")
    print("=" * 60)
    print()
    
    # Start callback server
    print("[1] Starting OAuth callback server on port 1455...")
    oauth_server.start()
    
    # Start auth flow
    print("[2] Starting OAuth authorization flow...")
    auth_url = await chatgpt_client.start_auth_flow()
    
    print()
    print("Please open this URL in your browser to authenticate:")
    print()
    print(auth_url)
    print()
    print("After logging in with your ChatGPT account, you'll be redirected")
    print("to localhost:1455/auth/callback with an authorization code.")
    print()
    print("Waiting for authentication...")
    print()
    
    # Wait for callback
    result = oauth_server.wait_for_code(timeout=300.0)
    
    if result:
        code, state = result
        print(f"[3] Received authorization code: {code[:20]}...")
        
        # Complete auth flow
        print("[4] Exchanging code for tokens...")
        success = await chatgpt_client.complete_auth_flow(code, state)
        
        if success:
            print()
            print("=" * 60)
            print("AUTHENTICATION SUCCESSFUL!")
            print("=" * 60)
            print()
            print("Available models via ChatGPT OAuth:")
            for model_id, model_info in AVAILABLE_MODELS.items():
                print(f"  - {model_id}: {model_info['name']}")
                print(f"    Variants: {', '.join(model_info['variants'])}")
            
            print()
            print("You can now use GPT-5.x models for your readings!")
            print()
            
            # Test a simple API call
            print("[5] Testing API call to GPT-5.2...")
            try:
                response = await chatgpt_client.get_model_response(
                    messages=[{"role": "user", "content": "Hello, what model are you?"}],
                    model="gpt-5.2",
                    max_tokens=100
                )
                print(f"Response: {response[:200]}...")
                print()
                print("API call successful!")
            except Exception as e:
                print(f"API call failed (expected if not authenticated): {e}")
        else:
            print()
            print("Authentication failed. Please try again.")
    else:
        print()
        print("Timeout waiting for authentication. Please try again.")
    
    oauth_server.stop()


if __name__ == "__main__":
    asyncio.run(test_oauth_flow())
