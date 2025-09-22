from database.database import SessionLocal
from database.models import Lead
from datetime import datetime

def save_lead(data):
    session = SessionLocal()
    try:
        lead = Lead(
            name = data.get('name'),
            email = data.get('email'),
            phone = data.get('phone'),
            company = data.get('company'),
            website = data.get('website'),
            source = data.get('source'),
            date = datetime.utcnow()
        )
        session.add(lead)
        session.commit()
        session.refresh(lead)
        return lead
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()
