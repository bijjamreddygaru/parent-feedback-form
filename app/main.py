import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Import the API router
from app.api.endpoints import feedback
from app.services.agent import load_models  # Import a startup function

# Create the FastAPI app
app = FastAPI(
    title="Parent-University Feedback Agent",
    description="An AI agent to analyze and route parent feedback.",
    version="1.0.0"
)

# --- Startup Event ---
# This is a good place to load models, check API keys, etc.
@app.on_event("startup")
def on_startup():
    load_models()  # This function in agent.py will load env vars

# --- API Routers ---
# Include the feedback API endpoints
app.include_router(feedback.router, prefix="/api/v1", tags=["Feedback"])

# --- Static Frontend ---
# Mount the 'static' directory to serve files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", include_in_schema=False)
async def read_index():
    """
    Serves the main index.html file from the 'static' directory.
    """
    return FileResponse("static/index.html")

# --- Main execution ---
if __name__ == "__main__":
    # This is for debugging only.
    # Use `uvicorn app.main:app --reload` in production/development
    uvicorn.run(app, host="127.0.0.1", port=8000)