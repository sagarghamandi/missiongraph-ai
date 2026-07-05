from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.config import settings
from core.database import init_db
from routers import auth, core, vendorgraph, organizationtwin

app = FastAPI(
    title="MissionGraph AI API",
    version=settings.version,
    description="Secure, provenance-aware AI platform for federal mission intelligence.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(core.router, prefix="/api/v1")
app.include_router(vendorgraph.router, prefix="/api/v1")
app.include_router(organizationtwin.router, prefix="/api/v1")


@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/")
def root():
    return {"message": "MissionGraph AI API", "version": settings.version, "docs": "/docs"}
