from fastapi import FastAPI
from app.database import Base, engine
from app.routes import router

app = FastAPI(title="Banking Transaction Demo API",
              description="Fake-money banking API for QA automation practice.", version="1.0.0")
app.include_router(router)

@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)

@app.get("/health", tags=["health"])
def health():
    return {"status": "ok", "service": "banking-transaction-demo"}

@app.get("/", include_in_schema=False)
def root():
    return {"message": "Banking QA demo API", "docs": "/docs"}
