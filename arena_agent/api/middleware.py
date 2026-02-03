import time
import logging

class AuthMiddleware:
    """
    Middleware for authenticating requests using cryptographic signatures.
    """
    def __init__(self, crypto_manager):
        self.crypto = crypto_manager

    def authenticate(self, message: str, signature: str, address: str) -> bool:
        return self.crypto.verify_signature(message, signature, address)

class RateLimiter:
    """
    Simple in-memory rate limiter for API protection.
    """
    def __init__(self, limit: int = 100, window: int = 60):
        self.limit = limit
        self.window = window
        self.requests = {}

    def is_allowed(self, client_id: str) -> bool:
        now = time.time()
        if client_id not in self.requests:
            self.requests[client_id] = []

        # Keep only requests within the current window
        self.requests[client_id] = [t for t in self.requests[client_id] if now - t < self.window]

        if len(self.requests[client_id]) < self.limit:
            self.requests[client_id].append(now)
            return True
        return False
