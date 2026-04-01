import logging
from fastapi.responses import JSONResponse
from fastapi import HTTPException, Request
from datetime import datetime
from functools import wraps


def safe_endpoint(name: str):
    """Decorator for uniform error responses on endpoints."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except HTTPException:
                raise
            except Exception as e:
                logging.error(f"[{name}] Unexpected error: {e}", exc_info=True)
                return JSONResponse(
                    status_code=500,
                    content={
                        "error": "Internal Server Error",
                        "message": str(e),
                        "context": name,
                        "timestamp": datetime.utcnow().isoformat(),
                    },
                )
        return wrapper
    return decorator


async def global_exception_handler(request: Request, exc: Exception):
    logging.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Unhandled internal error",
            "path": str(request.url),
            "timestamp": datetime.utcnow().isoformat(),
        },
    )
