# background_tasks.py

import asyncio
import logging
from sqlalchemy.orm import Session
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import aiosmtplib
from models import Saller
from database_config import get_db_session # Предположим, у вас есть функция для получения сессии

# Настройки SMTP (замените на реальные)
SMTP_HOST = "smtp.example.com"
SMTP_PORT = 587
SMTP_USER = "your_username"
SMTP_PASSWORD = "your_password"

logger = logging.getLogger(__name__)

async def send_email(subject: str, body: str, recipient_email: str):
    """
    Асинхронно отправляет электронное письмо.
    """
    msg = MIMEMultipart()
    msg["From"] = SMTP_USER
    msg["To"] = recipient_email
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain"))

    try:
        async with aiosmtplib.SMTP(hostname=SMTP_HOST, port=SMTP_PORT, use_tls=True) as server:
            await server.login(SMTP_USER, SMTP_PASSWORD)
            await server.send_message(msg)
        logger.info(f"Email sent successfully to {recipient_email}")
    except Exception as e:
        logger.error(f"Failed to send email to {recipient_email}: {e}")

async def collect_and_send_statistics(db: Session, recipient_email: str):
    """
    Собирает статистику по продавцам и отправляет её на почту.
    """
    # Пример статистики (реализуйте логику под свои данные)
    # Предположим, у нас есть виртуальные данные для демонстрации
    # В реальности вы бы делали запросы к другим таблицам (например, Orders, Products),
    # связанным с Saller, чтобы получить количество продаж, товаров и т.д.
    # Ниже приведен упрощённый пример.

    sallers = db.query(Saller).all()
    report_body_lines = ["Отчет по статистике продавцов:\n"]

    for saller in sallers:
        # В реальности это были бы агрегированные запросы к связанным таблицам
        sales_count = 100  # Заглушка
        products_count = 50  # Заглушка
        shipments_count = 25  # Заглушка (например, за последний месяц)

        report_line = (
            f"ID: {saller.id}, Имя: {saller.name}\n"
            f"  - Количество продаж: {sales_count}\n"
            f"  - Количество товаров: {products_count}\n"
            f"  - Количество отгрузок за месяц: {shipments_count}\n\n"
        )
        report_body_lines.append(report_line)

    report_body = "".join(report_body_lines)

    await send_email(
        subject="Ежемесячный отчет по продавцам",
        body=report_body,
        recipient_email=recipient_email
    )

# Инициализация планировщика (синглтон или глобальная переменная)
scheduler = AsyncIOScheduler()

def start_scheduler():
    """
    Запускает планировщик фоновых задач.
    """
    # Пример: запуск задачи каждые 30 секунд для тестирования.
    # В реальности, возможно, раз в день или неделю.
    scheduler.add_job(
        id='send_stats_report',
        func=collect_and_send_statistics,
        trigger=IntervalTrigger(seconds=30), # Измените на нужный интервал (например, weeks=1)
        args=[next(get_db_session()), "default_recipient@example.com"], # Замените на реальный email или передавайте динамически
        replace_existing=True
    )
    scheduler.start()
    logger.info("Scheduler started.")

def stop_scheduler():
    """
    Останавливает планировщик фоновых задач.
    """
    scheduler.shutdown()
    logger.info("Scheduler stopped.")