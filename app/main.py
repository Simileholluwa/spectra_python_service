# /app/main.py
from fastapi import FastAPI
from app.api.router import router as api_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Spectra Vector Service",
    description="Handles deduplication, tag generation, and vector storage for SpectraArts",
    version="0.1.0"
)

# Optional: CORS config (adjust origins as needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routes
app.include_router(api_router, prefix="/api")

@app.get("/")
def root():
    return {"message": "Spectra Vector Service is running."}
