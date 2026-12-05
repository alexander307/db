from fastapi import FastAPI
from app.routers.users import router as users_router
from app.routers.tickets import router as tickets_router

app = FastAPI(
    title="User Database API",
    description="REST API for managing users in the user_db MySQL database.",
    version="1.0.0",
)

app.include_router(users_router)
app.include_router(tickets_router)


@app.get("/health")
def health_check():
    """Simple health check endpoint."""
    return {"status": "ok"}
