from fastapi import APIRouter

from app.api.v1 import apartments, auth, conversations, investigations, messages, users, viewings

api_v1_router = APIRouter(prefix="/api/v1")

api_v1_router.include_router(auth.router)
api_v1_router.include_router(users.router)
api_v1_router.include_router(investigations.router)
api_v1_router.include_router(apartments.router)
api_v1_router.include_router(viewings.router)
api_v1_router.include_router(conversations.router)
api_v1_router.include_router(messages.router)
