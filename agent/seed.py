from app.models import init_db, SessionLocal, User

if __name__ == '__main__':
    init_db()
    db = SessionLocal()
    try:
        # Добавим пару демо-клиентов
        if db.query(User).count() == 0:
            u1 = User(name='Иван Петров', email='ivan@example.com', hobbies='путешествия,фотография', timezone='Europe/Moscow', wants_email=True)
            u2 = User(name='Ольга Смирнова', email='olga@example.com', hobbies='кулинария,садоводство', timezone='Europe/Moscow', wants_email=True)
            db.add_all([u1, u2])
            db.commit()
            print('Seed data created')
        else:
            print('DB already has data')
    finally:
        db.close()
