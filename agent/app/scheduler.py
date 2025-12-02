import os
import datetime
import logging
from jinja2 import Environment, FileSystemLoader
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session
from .models import SessionLocal, User

logger = logging.getLogger(__name__)

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), 'templates')
jinja_env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))

# Небольшой календарь праздников для примера (MM-DD)
HOLIDAYS = {
    '01-01': ('Новый год', ['путешествия', 'кулинария']),
    '02-14': ('День всех влюблённых', ['романтика', 'поэзия']),
    '03-08': ('Международный женский день', ['цветы', 'косметика']),
    '05-01': ('Праздник труда', ['ремесла', 'садоводство']),
    '12-25': ('Рождество', ['музыка', 'искусство']),
}

LOG_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'sent_messages.log'))

def render_message(name: str, holiday: str, hobby: str) -> str:
    tmpl = jinja_env.get_template('congrats.txt')
    return tmpl.render(name=name, holiday=holiday, hobby=hobby)

def send_via_smtp(to_email: str, subject: str, body: str):
    import smtplib
    from email.mime.text import MIMEText

    host = os.environ.get('SMTP_HOST')
    port = int(os.environ.get('SMTP_PORT', '587'))
    user = os.environ.get('SMTP_USER')
    password = os.environ.get('SMTP_PASS')
    from_email = os.environ.get('FROM_EMAIL', user)

    if not host or not user or not password:
        logger.info('SMTP not configured - falling back to logging. Message to %s:\n%s', to_email, body)
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(f"To: {to_email}\nSubject: {subject}\n\n{body}\n{'-'*40}\n")
        return

    msg = MIMEText(body, 'plain', 'utf-8')
    msg['Subject'] = subject
    msg['From'] = from_email
    msg['To'] = to_email

    with smtplib.SMTP(host, port) as smtp:
        smtp.starttls()
        smtp.login(user, password)
        smtp.sendmail(from_email, [to_email], msg.as_string())

    logger.info('Sent email to %s via SMTP', to_email)


def check_and_send_once(db: Session):
    today = datetime.date.today().strftime('%m-%d')
    holiday_info = HOLIDAYS.get(today)
    if not holiday_info:
        return  # сегодня не из нашего тестового списка

    holiday_name, target_hobbies = holiday_info
    users = db.query(User).all()
    for u in users:
        if not u.wants_email:
            continue
        user_hobbies = [h.strip().lower() for h in (u.hobbies or '').split(',') if h.strip()]
        # если пересечение хобби
        matched = None
        for h in user_hobbies:
            if h in target_hobbies:
                matched = h
                break
        # если нет специфики, всё равно можно поздравить
        hobby_for_msg = matched or (user_hobbies[0] if user_hobbies else 'ваши интересы')
        body = render_message(u.name, holiday_name, hobby_for_msg)
        send_via_smtp(u.email, f'Поздравляем с {holiday_name}', body)


def check_and_send_now():
    db = SessionLocal()
    try:
        check_and_send_once(db)
    finally:
        db.close()


def start_scheduler():
    scheduler = BackgroundScheduler()
    # Для демо: запускать проверку каждую минуту; в проде настроить cron на 09:00
    scheduler.add_job(check_and_send_now, 'interval', minutes=1, id='congrats_job', replace_existing=True)
    scheduler.start()
    logger.info('Scheduler started (demo every minute).')
    return scheduler
