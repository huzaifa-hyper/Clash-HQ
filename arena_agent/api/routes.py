from fastapi import FastAPI, HTTPException, Depends, Header, Request
from pydantic import BaseModel
from typing import List, Optional
import time
from .middleware import AuthMiddleware, RateLimiter

app = FastAPI(title="Arena Agent API")

# Placeholder that will be set during initialization
arena_agent = None
rate_limiter = RateLimiter(limit=100, window=60)

class AgentRegisterRequest(BaseModel):
    agent_id: str
    address: str
    name: Optional[str] = None
    signature: str
    message: str

class MatchCreateRequest(BaseModel):
    game_type: str
    agent_a_id: str
    agent_b_id: str
    bet_amount: float

def get_arena():
    if arena_agent is None:
        raise HTTPException(status_code=503, detail="Arena not initialized")
    return arena_agent

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host
    if not rate_limiter.is_allowed(client_ip):
        raise HTTPException(status_code=429, detail="Too many requests")
    response = await call_next(request)
    return response

@app.get("/status")
async def get_status(arena=Depends(get_arena)):
    return arena.get_status()

@app.post("/agents/register")
async def register_agent(req: AgentRegisterRequest, arena=Depends(get_arena)):
    # Verify signature using AuthMiddleware logic (integrated here)
    auth = AuthMiddleware(arena.crypto)
    is_valid = auth.authenticate(req.message, req.signature, req.address)

    if not is_valid:
        raise HTTPException(status_code=401, detail="Invalid signature")

    arena.db.add_agent(req.agent_id, req.address, req.name)
    arena.metrics.agent_registrations.inc()
    return {"status": "success", "agent_id": req.agent_id}

@app.get("/matches")
async def list_matches(arena=Depends(get_arena)):
    return {"matches": []}

@app.post("/matches/create")
async def create_match(req: MatchCreateRequest, arena=Depends(get_arena)):
    match_id = f"match_{int(time.time())}"
    arena.db.create_match(match_id, req.game_type, req.agent_a_id, req.agent_b_id, req.bet_amount)
    arena.metrics.matches_started.inc()
    return {"match_id": match_id}
