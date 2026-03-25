import requests
from sqlalchemy.orm import Session
from models.customer import Customer
from config import settings


def fetch_all_customers():
    page = 1
    limit = 10
    all_data = []

    while True:
        res = requests.get(
            f"{settings.FLASK_BASE_URL}/api/customers",
            params={"page": page, "limit": limit}
        )
        res.raise_for_status()

        payload = res.json()
        all_data.extend(payload["data"])

        if len(all_data) >= payload["total"]:
            break

        page += 1

    return all_data


def upsert_customers(db: Session, customers):
    count = 0

    for c in customers:
        obj = db.query(Customer).filter_by(customer_id=c["customer_id"]).first()

        if obj:
            for k, v in c.items():
                setattr(obj, k, v)
        else:
            db.add(Customer(**c))

        count += 1

    db.commit()
    return count