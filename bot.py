# Telegram Debt Collection Bot (bot.py)
import asyncio
import csv
import os
import logging
from datetime import datetime, timedelta
import sqlite3
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

TOKEN = os.environ.get('TG_BOT_TOKEN', '<PUT_YOUR_TOKEN_HERE>')
DATABASE = os.environ.get('BOT_DB','debtbot.db')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS clients(id INTEGER PRIMARY KEY, name TEXT, phone TEXT, debt_amount REAL, notes TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, title TEXT, description TEXT, client_id INTEGER, status TEXT)''')
    conn.commit()
    conn.close()

def db_query(query, params=(), one=False):
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute(query, params)
    rows = c.fetchall()
    conn.commit()
    conn.close()
    return rows[0] if one and rows else rows

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Xin chào! Gõ /help để xem lệnh.")

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "/newclient - tạo khách hàng\n/newtask - tạo task\n/listtasks - liệt kê task\n/complete - hoàn thành task"
    await update.message.reply_text(text)

async def newclient(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.partition(' ')[2]
    if not text: return await update.message.reply_text("Cú pháp: /newclient Tên | 0988 | 2000000 | ghi chú")
    parts = [p.strip() for p in text.split('|')]
    name, phone, debt, notes = parts[0], parts[1], float(parts[2]), parts[3] if len(parts)>3 else ''
    db_query('INSERT INTO clients(name,phone,debt_amount,notes) VALUES(?,?,?,?)',(name,phone,debt,notes))
    await update.message.reply_text(f'Đã tạo khách hàng {name}.')

async def listtasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    rows = db_query('SELECT id,title,status FROM tasks')
    if not rows: return await update.message.reply_text("Không có task nào.")
    lines = [f'#{tid} {title} [{status}]' for tid,title,status in rows]
    await update.message.reply_text("\n".join(lines))

async def complete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.partition(' ')[2]
    if not text.isdigit(): return await update.message.reply_text("Cú pháp: /complete task_id")
    task_id = int(text)
    db_query('UPDATE tasks SET status=? WHERE id=?',('done',task_id))
    await update.message.reply_text(f'Task #{task_id} đã hoàn thành.')

async def main():
    init_db()
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('help', help_cmd))
    app.add_handler(CommandHandler('newclient', newclient))
    app.add_handler(CommandHandler('listtasks', listtasks))
    app.add_handler(CommandHandler('complete', complete))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, lambda u,c: u.message.reply_text("Lệnh không hợp lệ.")))
    await app.run_polling()

if __name__ == '__main__':
    asyncio.run(main())
