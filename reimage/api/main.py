"""ReImage API."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from reimage import __version__
from reimage.api.routes import convert, background, color, vectorize, projects, templates

app = FastAPI(
    title="ReImage API",
    description="Image processing API for logo creation and refinement",
    version=__version__,
)

# CORS for web frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(convert.router)
app.include_router(background.router)
app.include_router(color.router)
app.include_router(vectorize.router)
app.include_router(projects.router)
app.include_router(templates.router)


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/version")
async def version():
    """Get API version."""
    return {"version": __version__}
