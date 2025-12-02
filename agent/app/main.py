import os
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from .models import init_db, SessionLocal, User
from . import scheduler as congrats_scheduler

app = FastAPI(title='Bank Congratulation Bot')

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    hobbies: Optional[List[str]] = None
    timezone: Optional[str] = 'UTC'
    wants_email: Optional[bool] = True

@app.on_event('startup')
def on_startup():
    init_db()
    # запуск планировщика (демо)
    congrats_scheduler.start_scheduler()

@app.post('/users')
def create_user(payload: UserCreate):
    db = SessionLocal()
    try:
        # Нормализуем hobbies, избегая проблем с None
        hobbies_list = payload.hobbies or []
        u = User(
            name=payload.name,
            email=payload.email,
            hobbies=','.join([h.strip().lower() for h in hobbies_list]) if hobbies_list else '',
            timezone=payload.timezone,
            wants_email=payload.wants_email,
        )
        db.add(u)
        db.commit()
        db.refresh(u)
        return {'id': u.id, 'name': u.name}
    finally:
        db.close()

@app.get('/users')
def list_users():
    db = SessionLocal()
    try:
        users = db.query(User).all()
        return [{'id': u.id, 'name': u.name, 'email': u.email, 'hobbies': u.hobbies, 'wants_email': u.wants_email} for u in users]
    finally:
        db.close()

@app.post('/send-now')
def send_now():
    # тестовый ручной запуск рассылки
    congrats_scheduler.check_and_send_now()
    return {'status': 'ok', 'note': 'Check-and-send executed'}
