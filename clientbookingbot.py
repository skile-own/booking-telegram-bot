import random
import asyncio
import json
import os

from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

load_dotenv()

TOKEN = os.getenv("TOKEN")

bookings = {} 

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    
    keyboard = [
    ["💇 Стрижка"],
    ["📸 Фотосессия"],
    ["🎓 Репетиторство"]
]
    markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )

    await update.message.reply_text(
        "Выбери действие:",
        reply_markup=markup
    )

async def bookings_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    
    
    if len(bookings) == 0:
        await update.message.reply_text(
            "Записей пока нет"
        )
        return

    text = "📋 Все записи:\n\n"

    for user_id, booking in bookings.items():

        text += (
            f"👤 {booking.get('name', 'Без имени')}\n"
            f"Услуга: {booking.get('service', '-')}\n"
            f"Дата: {booking.get('date', '-')}\n"
            f"Время: {booking.get('time', '-')}\n\n"
        )

    await update.message.reply_text(text)
        
async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    
    text = update.message.text
    user_id = update.effective_user.id
    
    if text in [
        "💇 Стрижка",
        "📸 Фотосессия",
        "🎓 Репетиторство"
    ]:
        
        user_name = update.effective_user.first_name
    
        bookings[user_id] = {
            "name": user_name,
            "service": text
        }
        
        save_bookings()
    
        keyboard = [
        ["Сегодня"],
        ["Завтра"],
        ["Послезавтра"]
        ]

        markup = ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True
        )

        await update.message.reply_text(
            "Выберите дату:",
            reply_markup=markup
        )
        
    elif text in [
        "Сегодня",
        "Завтра",
        "Послезавтра"
    ]:
            
        if user_id not in bookings:
            await update.message.reply_text(
                "Сначала выберите услугу"
            )
            return
            
        bookings[user_id]["date"] = text
        
        save_bookings()

        keyboard = [
            ["10:00"],
            ["12:00"],
            ["14:00"],
            ["16:00"]
        ]

        markup = ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True
        )
        


        await update.message.reply_text(
            "Выберите время:",
            reply_markup=markup
        )
                
    elif text in [
        "10:00",
        "12:00",
        "14:00",
        "16:00"
    ]:
        
        if user_id not in bookings:
            await update.message.reply_text(
                "Сначала выберите услугу"
            )
            return
        
        for booking_user_id, booking in bookings.items():

            if booking_user_id == user_id:
                continue

            if (
                booking.get("date") == bookings[user_id]["date"]
                and booking.get("time") == text
            ):
                await update.message.reply_text(
                    "❌ Это время уже занято"
                )
                return
        
        bookings[user_id]["time"] = text
        
        save_bookings()
        

    
        await update.message.reply_text(
        f"✅ Запись создана!\n\n"
        f"Услуга: {bookings[user_id]['service']}\n"
        f"Дата: {bookings[user_id]['date']}\n"
        f"Время: {bookings[user_id]['time']}"
    )
           
    
def save_bookings():

    with open("bookings.json", "w", encoding="utf-8") as file:
        json.dump(bookings, file, ensure_ascii=False)


def load_bookings():

    global bookings

    try:
        with open("bookings.json", "r", encoding="utf-8") as file:
            bookings = json.load(file)

        bookings = {
            int(user_id): data
            for user_id, data in bookings.items()
        }

    except FileNotFoundError:
        bookings = {}
        
load_bookings()

async def mybooking(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id
    
    if user_id in bookings:
        booking = bookings[user_id]
        await update.message.reply_text(
            f"📋 Ваша запись\n\n"
            f"Услуга: {booking['service']}\n"
            f"Дата: {booking['date']}\n"
            f"Время: {booking['time']}"
        )
        
    else:
        await update.message.reply_text(
            "У вас нет записи"
        ) 
        
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    
    user_id = update.effective_user.id
    
    if user_id in bookings:
        del bookings[user_id]
        save_bookings()
        await update.message.reply_text(
            "❌ Запись отменена"
        )
    else:
        await update.message.reply_text(
            "У вас нет активной записи"
        )
        
async def free(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if len(context.args) == 0:
        await update.message.reply_text(
            "Использование:\n/free Сегодня\n/free Завтра"
        )
        return

    date = " ".join(context.args)

    times = [
        "10:00",
        "12:00",
        "14:00",
        "16:00"
    ]

    text = f"📅 Свободное время ({date})\n\n"

    for time in times:

        busy = False

        for booking in bookings.values():

            if (
                booking.get("date") == date
                and booking.get("time") == time
            ):
                busy = True
                break

        if busy:
            text += f"❌ {time}\n"
        else:
            text += f"✅ {time}\n"

    await update.message.reply_text(text)
    
        

app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("mybooking", mybooking))
app.add_handler(CommandHandler("free", free))
app.add_handler(CommandHandler("cancel", cancel))
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT, menu))
app.add_handler(CommandHandler("bookings", bookings_list))
    
app.run_polling()