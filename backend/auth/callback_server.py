"""
OAuth Callback Server for ChatGPT Authentication

Runs a local HTTP server to handle the OAuth callback from Auth0.
"""

import asyncio
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
from typing import Optional, Callable


class OAuthCallbackHandler(BaseHTTPRequestHandler):
    """Handle OAuth callback requests."""
    
    auth_code: Optional[str] = None
    auth_state: Optional[str] = None
    
    def do_GET(self):
        """Handle GET request to callback URL."""
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        
        if "code" in params:
            OAuthCallbackHandler.auth_code = params["code"][0]
            OAuthCallbackHandler.auth_state = params.get("state", [None])[0]
            
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b"""
                <html>
                <head><title>Authentication Successful</title></head>
                <body style="font-family: sans-serif; text-align: center; padding: 50px;">
                    <h1>Authentication Successful!</h1>
                    <p>You can close this window and return to the application.</p>
                    <script>
                        setTimeout(function() { window.close(); }, 2000);
                    </script>
                </body>
                </html>
            """)
        else:
            error = params.get("error", ["unknown"])[0]
            error_desc = params.get("error_description", ["No description"])[0]
            
            self.send_response(400)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(f"""
                <html>
                <head><title>Authentication Failed</title></head>
                <body style="font-family: sans-serif; text-align: center; padding: 50px;">
                    <h1>Authentication Failed</h1>
                    <p>Error: {error}</p>
                    <p>Description: {error_desc}</p>
                </body>
                </html>
            """.encode())
    
    def log_message(self, format, *args):
        """Suppress default logging."""
        pass


class OAuthCallbackServer:
    """Local server to handle OAuth callbacks."""
    
    def __init__(self, port: int = 1455):
        self.port = port
        self.server: Optional[HTTPServer] = None
        self.thread: Optional[threading.Thread] = None
    
    def start(self):
        """Start the callback server in a background thread."""
        self.server = HTTPServer(("localhost", self.port), OAuthCallbackHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        print(f"[OAUTH] Callback server started on port {self.port}")
    
    def stop(self):
        """Stop the callback server."""
        if self.server:
            self.server.shutdown()
            print(f"[OAUTH] Callback server stopped")
    
    def wait_for_code(self, timeout: float = 300.0) -> Optional[tuple]:
        """Wait for the authorization code to arrive."""
        import time
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            if OAuthCallbackHandler.auth_code is not None:
                code = OAuthCallbackHandler.auth_code
                state = OAuthCallbackHandler.auth_state
                OAuthCallbackHandler.auth_code = None
                OAuthCallbackHandler.auth_state = None
                return (code, state)
            time.sleep(0.1)
        
        return None


# Global server instance
oauth_server = OAuthCallbackServer()
