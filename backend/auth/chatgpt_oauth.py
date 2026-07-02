"""
ChatGPT OAuth Integration for Super Vedic Astrology

Uses the official OpenAI Codex OAuth flow to authenticate with ChatGPT Plus/Pro
subscriptions and access GPT-5.x models via the Codex backend.

OAuth Flow:
1. Generate PKCE challenge + state
2. User opens authorization URL in browser
3. User logs in with ChatGPT credentials
4. Auth0 redirects to localhost:1455/auth/callback with authorization code
5. Exchange code for access token + refresh token
6. Use access token to call Codex API (ChatGPT backend)

Based on: https://github.com/numman-ali/opencode-openai-codex-auth
"""

import hashlib
import base64
import secrets
import json
import time
import asyncio
import os
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass
from urllib.parse import urlencode
import httpx

# OAuth constants (from openai/codex)
CLIENT_ID = "app_EMoamEEZ73f0CkXaXp7hrann"
AUTHORIZE_URL = "https://auth.openai.com/oauth/authorize"
TOKEN_URL = "https://auth.openai.com/oauth/token"
REDIRECT_URI = "http://localhost:1455/auth/callback"
SCOPE = "openid profile email offline_access api.connectors.read api.connectors.invoke"
CODEX_AUTH_PATH = Path(os.getenv("CODEX_AUTH_PATH", Path.home() / ".codex" / "auth.json"))

# Codex API endpoint (ChatGPT Codex backend)
CODEX_API_BASE = "https://chatgpt.com/backend-api/codex"
CODEX_RESPONSES_ENDPOINT = f"{CODEX_API_BASE}/responses?client_version=1.0.0"

# Available models via ChatGPT OAuth
AVAILABLE_MODELS = {
    "gpt-5.5": {"name": "GPT-5.5", "variants": ["none", "low", "medium", "high", "xhigh"]},
    "gpt-5.4": {"name": "GPT-5.4", "variants": ["none", "low", "medium", "high", "xhigh"]},
    "gpt-5.4-mini": {"name": "GPT-5.4 Mini", "variants": ["none", "low", "medium", "high"]},
    "gpt-5.2": {"name": "GPT-5.2", "variants": ["none", "low", "medium", "high", "xhigh"]},
    "gpt-5.2-codex": {"name": "GPT-5.2 Codex", "variants": ["low", "medium", "high", "xhigh"]},
    "gpt-5.1-codex-max": {"name": "GPT-5.1 Codex Max", "variants": ["low", "medium", "high", "xhigh"]},
    "gpt-5.1-codex": {"name": "GPT-5.1 Codex", "variants": ["low", "medium", "high"]},
    "gpt-5.1-codex-mini": {"name": "GPT-5.1 Codex Mini", "variants": ["medium", "high"]},
    "gpt-5.1": {"name": "GPT-5.1", "variants": ["none", "low", "medium", "high"]},
}


@dataclass
class PKCEPair:
    verifier: str
    challenge: str


@dataclass
class OAuthTokens:
    access_token: str
    refresh_token: str
    expires_at: float
    id_token: Optional[str] = None


@dataclass
class AuthState:
    tokens: Optional[OAuthTokens] = None
    is_authenticated: bool = False
    user_email: Optional[str] = None


def generate_pkce() -> PKCEPair:
    """Generate PKCE verifier and challenge for OAuth."""
    verifier = secrets.token_urlsafe(32)
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return PKCEPair(verifier=verifier, challenge=challenge)


def generate_state() -> str:
    """Generate random state for OAuth."""
    return secrets.token_hex(16)


def create_authorization_url(pkce: PKCEPair, state: str) -> str:
    """Create the OAuth authorization URL."""
    params = {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "scope": SCOPE,
        "code_challenge": pkce.challenge,
        "code_challenge_method": "S256",
        "state": state,
        "id_token_add_organizations": "true",
        "codex_cli_simplified_flow": "true",
        "originator": "codex_cli_rs",
    }
    return f"{AUTHORIZE_URL}?{urlencode(params)}"


def load_codex_cli_tokens() -> Optional[OAuthTokens]:
    """Load ChatGPT OAuth tokens produced by `codex login`."""
    if not CODEX_AUTH_PATH.exists():
        return None

    try:
        data = json.loads(CODEX_AUTH_PATH.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[OAUTH] Failed to read Codex auth file: {exc}")
        return None

    if data.get("auth_mode") != "chatgpt":
        return None

    tokens = data.get("tokens") or {}
    access_token = tokens.get("access_token")
    refresh_token = tokens.get("refresh_token")
    if not access_token or not refresh_token:
        return None

    expires_at = time.time() + 3600
    try:
        payload = access_token.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        claims = json.loads(base64.urlsafe_b64decode(payload.encode()))
        expires_at = float(claims.get("exp", expires_at))
    except Exception:
        pass

    return OAuthTokens(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_at=expires_at,
        id_token=tokens.get("id_token"),
    )


async def exchange_code_for_tokens(
    code: str,
    verifier: str,
    redirect_uri: str = REDIRECT_URI
) -> Optional[OAuthTokens]:
    """Exchange authorization code for access and refresh tokens."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "client_id": CLIENT_ID,
                "code": code,
                "code_verifier": verifier,
                "redirect_uri": redirect_uri,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        
        if response.status_code != 200:
            print(f"[OAUTH] Token exchange failed: {response.status_code}")
            print(f"[OAUTH] Response: {response.text}")
            return None
        
        data = response.json()
        
        if not all(key in data for key in ["access_token", "refresh_token", "expires_in"]):
            print(f"[OAUTH] Token response missing fields: {data}")
            return None
        
        return OAuthTokens(
            access_token=data["access_token"],
            refresh_token=data["refresh_token"],
            expires_at=time.time() + data["expires_in"],
            id_token=data.get("id_token"),
        )


async def refresh_access_token(refresh_token: str) -> Optional[OAuthTokens]:
    """Refresh access token using refresh token."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            TOKEN_URL,
            data={
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
                "client_id": CLIENT_ID,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        
        if response.status_code != 200:
            print(f"[OAUTH] Token refresh failed: {response.status_code}")
            return None
        
        data = response.json()
        
        if not all(key in data for key in ["access_token", "refresh_token", "expires_in"]):
            print(f"[OAUTH] Refresh response missing fields: {data}")
            return None
        
        return OAuthTokens(
            access_token=data["access_token"],
            refresh_token=data["refresh_token"],
            expires_at=time.time() + data["expires_in"],
            id_token=data.get("id_token"),
        )


async def get_valid_token(tokens: OAuthTokens) -> Optional[str]:
    """Get a valid access token, refreshing if needed."""
    if time.time() < tokens.expires_at - 60:  # 60 second buffer
        return tokens.access_token
    
    print("[OAUTH] Token expired, refreshing...")
    new_tokens = await refresh_access_token(tokens.refresh_token)
    if new_tokens:
        return new_tokens.access_token
    
    return None


def build_codex_headers(access_token: str) -> Dict[str, str]:
    """Build headers required by the ChatGPT Codex backend."""
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "originator": "codex_cli_rs",
        "User-Agent": "codex_cli_rs/0.0.0 (Super Vedic Astrology)",
    }

    try:
        parts = access_token.split(".")
        if len(parts) >= 2:
            payload = parts[1] + "=" * (-len(parts[1]) % 4)
            claims = json.loads(base64.urlsafe_b64decode(payload.encode()))
            acct_id = claims.get("https://api.openai.com/auth", {}).get("chatgpt_account_id")
            if isinstance(acct_id, str) and acct_id:
                headers["ChatGPT-Account-ID"] = acct_id
    except Exception:
        pass

    return headers


async def call_codex_api(
    messages: list,
    model: str = "gpt-5.2",
    tokens: OAuthTokens = None,
    temperature: float = 0.7,
    max_tokens: int = 4096,
    reasoning_effort: str = "medium"
) -> Dict[str, Any]:
    """
    Call the ChatGPT Codex backend with OAuth authentication.

    Notes:
    - Uses chatgpt.com/backend-api/codex, not api.openai.com/v1/responses
    - Requires stream=true
    - Requires Codex-style headers (originator, User-Agent, ChatGPT-Account-ID)
    - Omits temperature/max_output_tokens because the Codex backend is stricter
    """
    if not tokens:
        return {"error": "No OAuth tokens provided", "content": "", "tokens_used": 0}

    access_token = await get_valid_token(tokens)
    if not access_token:
        return {"error": "Failed to get valid access token", "content": "", "tokens_used": 0}

    instructions = "You are a helpful assistant."
    input_msgs = []
    for msg in messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        if role == "system":
            instructions = content if isinstance(content, str) else str(content)
        else:
            input_msgs.append({
                "role": role,
                "content": content if isinstance(content, str) else str(content)
            })

    body: Dict[str, Any] = {
        "model": model,
        "instructions": instructions,
        "input": input_msgs or [{"role": "user", "content": ""}],
        "store": False,
        "stream": True,
    }

    if reasoning_effort and reasoning_effort != "none":
        effort = "low" if reasoning_effort == "minimal" else reasoning_effort
        body["reasoning"] = {"effort": effort, "summary": "auto"}
        body["include"] = ["reasoning.encrypted_content"]

    headers = build_codex_headers(access_token)

    content = ""
    tokens_used = 0

    async with httpx.AsyncClient() as client:
        async with client.stream(
            "POST",
            CODEX_RESPONSES_ENDPOINT,
            json=body,
            headers=headers,
            timeout=120.0,
        ) as response:
            if response.status_code != 200:
                error_text = await response.aread()
                error_text_decoded = error_text.decode(errors="replace")[:500]
                print(f"[CODEX] API call failed: {response.status_code}")
                print(f"[CODEX] Response: {error_text_decoded}")
                return {
                    "error": f"API call failed: {response.status_code}",
                    "content": "",
                    "tokens_used": 0,
                }

            async for line in response.aiter_lines():
                if not line or not line.startswith("data: "):
                    continue
                raw = line[6:]
                if raw.strip() == "[DONE]":
                    continue
                try:
                    event = json.loads(raw)
                except json.JSONDecodeError:
                    continue

                event_type = event.get("type", "")
                if event_type == "response.output_text.delta":
                    content += event.get("delta", "")
                elif event_type == "response.completed":
                    resp = event.get("response", {})
                    usage = resp.get("usage", {})
                    tokens_used = usage.get("total_tokens", 0)
                    if not content:
                        for item in resp.get("output", []):
                            if item.get("type") == "message":
                                for part in item.get("content", []):
                                    if part.get("type") == "output_text":
                                        content += part.get("text", "")

    return {
        "content": content,
        "tokens_used": tokens_used,
        "model": model,
    }


class ChatGPTOAuthClient:
    """Client for ChatGPT OAuth authentication and API calls."""
    
    def __init__(self):
        self.state = AuthState()
        self.pkce: Optional[PKCEPair] = None
        self.oauth_state: Optional[str] = None
    
    async def start_auth_flow(self) -> str:
        """Start the OAuth flow and return the authorization URL."""
        if self.load_codex_cli_auth():
            return "codex-cli-auth-loaded"
        self.pkce = generate_pkce()
        self.oauth_state = generate_state()
        return create_authorization_url(self.pkce, self.oauth_state)

    def load_codex_cli_auth(self) -> bool:
        tokens = load_codex_cli_tokens()
        if not tokens:
            return False
        self.state.tokens = tokens
        self.state.is_authenticated = True
        return True
    
    async def complete_auth_flow(self, code: str, state: str) -> bool:
        """Complete the OAuth flow with the authorization code."""
        if state != self.oauth_state:
            print("[OAUTH] State mismatch - possible CSRF attack")
            return False
        
        if not self.pkce:
            print("[OAUTH] No PKCE verifier - did you call start_auth_flow?")
            return False
        
        tokens = await exchange_code_for_tokens(code, self.pkce.verifier)
        if tokens:
            self.state.tokens = tokens
            self.state.is_authenticated = True
            return True
        
        return False
    
    async def get_model_response(
        self,
        messages: list,
        model: str = "gpt-5.2",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        reasoning_effort: str = "medium"
    ) -> str:
        """Get a response from a model via the Codex API."""
        if not self.state.is_authenticated or not self.state.tokens:
            self.load_codex_cli_auth()
        if not self.state.is_authenticated or not self.state.tokens:
            raise ValueError("Not authenticated - run `codex login` first")
        
        result = await call_codex_api(
            messages=messages,
            model=model,
            tokens=self.state.tokens,
            temperature=temperature,
            max_tokens=max_tokens,
            reasoning_effort=reasoning_effort,
        )
        
        if "error" in result:
            raise Exception(f"API error: {result['error']}")
        
        return result["content"]
    
    def get_available_models(self) -> list:
        """Get list of available models."""
        return [
            {"id": k, "name": v["name"], "variants": v["variants"]}
            for k, v in AVAILABLE_MODELS.items()
        ]


# Global client instance
chatgpt_client = ChatGPTOAuthClient()
