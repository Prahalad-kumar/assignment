from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal, engine, Base
from models.customer import Customer
from services.ingestion import fetch_all_customers, upsert_customers

app = FastAPI()

Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/ingest")
def ingest(db: Session = Depends(get_db)):
    try:
        data = fetch_all_customers()
        count = upsert_customers(db, data)
        return {"status": "success", "records_processed": count}
    except Exception:
        raise HTTPException(status_code=500, detail="Ingestion failed")


@app.get("/api/customers")
def get_customers(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    offset = (page - 1) * limit

    records = db.query(Customer).offset(offset).limit(limit).all()
    total = db.query(Customer).count()

    return {
        "data": [r.__dict__ for r in records],
        "total": total,
        "page": page,
        "limit": limit
    }


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    record = db.query(Customer).filter_by(customer_id=customer_id).first()

    if not record:
        raise HTTPException(status_code=404, detail="Customer not found")

    return record.__dict__