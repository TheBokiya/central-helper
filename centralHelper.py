import logging
import json
import re
import gspread
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from oauth2client.service_account import ServiceAccountCredentials

# 🔧 Load config
with open("config.json", "r") as f:
    config = json.load(f)

TELEGRAM_TOKEN = config["telegram_bot_token"]
GOOGLE_CREDS = config["google_sheets"]
SHEET_NAME = "Copy of Central Cafe (Operation)"
WORKSHEET_NAME = "Sale (Cash)"

# 📊 Google Sheets setup
try:
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_dict(GOOGLE_CREDS, scope)
    client = gspread.authorize(creds)
    sheet = client.open(SHEET_NAME).worksheet(WORKSHEET_NAME)
except Exception as e:
    logging.error(f"Failed to connect to Google Sheets: {e}")
    sheet = None

# 🧠 Extract data from the message
def extract_total_paid(text: str) -> str:
    match = re.search(r"Total Paid:\s*([\d,]+)", text)
    return match.group(1) if match else "N/A"

def extract_shift_closing_date(text: str) -> str:
    match = re.search(r"Shift Closing Time:\s*([\d]{1,2}/[\d]{1,2}/[\d]{4})", text)  # Matches dd/mm/yyyy
    return match.group(1) if match else "N/A"

# New function to process shift handover message
def process_shift_handover_message(text: str):
    shift_closing_date = extract_shift_closing_date(text)
    total_paid = extract_total_paid(text)
    if shift_closing_date == "N/A" or total_paid == "N/A":
        raise ValueError("Could not extract required data.")
    return shift_closing_date, total_paid

# 📝 Write to Google Sheet
def write_to_sheet(shift_closing_date: str, total_paid: str, message: str):
    if sheet:
        try:
            sheet.append_row([shift_closing_date, total_paid, message])
        except Exception as e:
            logging.error(f"Failed to write to Google Sheet: {e}")
            raise
    else:
        raise Exception("Google Sheets is not initialized.")

# 🤖 Telegram handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Send me the POS report or shift handover report, and I’ll log the revenue!")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text.startswith("[Shift Handover] Shift Handover Report"):
        if "Shift Closing Time" not in text or "Total Paid" not in text:
            await update.message.reply_text("⚠️ The message format is invalid. Please send a valid shift handover report.")
            return
            
        try:
            shift_closing_date, total_paid = process_shift_handover_message(text)
            await update.message.reply_text(f"📅 Date: {shift_closing_date}\n💰 Total Paid: {total_paid}")
            write_to_sheet(shift_closing_date, total_paid, text)
            await update.message.reply_text("✅ Total Paid logged to Google Sheet.")
        except ValueError as e:
            await update.message.reply_text(f"⚠️ {e}")
        except Exception as e:
            logging.error(f"Error processing message: {e}")
            await update.message.reply_text("❌ An error occurred while processing the message.")
    else:
        await update.message.reply_text("⚠️ Unrecognized message format. Please send a valid shift handover report.")

# 🚀 Bot setup
def main():
    logging.basicConfig(level=logging.INFO)
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    app.run_polling()

if __name__ == "__main__":
    main()

if not sheet:
    logging.error("Google Sheets is not initialized. Please check your credentials or permissions.")
