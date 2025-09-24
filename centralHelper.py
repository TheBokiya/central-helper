import logging
import re
import gspread
import os
from dotenv import load_dotenv
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from oauth2client.service_account import ServiceAccountCredentials

# 🔧 Load secrets from .env
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
SHEET_NAME = "Copy of Central Cafe (Operation)"
WORKSHEET_NAME = "Sale (Cash)"

# Prepare Google credentials from environment variables
GOOGLE_CREDS = {
    "type": os.getenv("GOOGLE_SHEETS_TYPE"),
    "project_id": os.getenv("GOOGLE_SHEETS_PROJECT_ID"),
    "private_key_id": os.getenv("GOOGLE_SHEETS_PRIVATE_KEY_ID"),
    "private_key": os.getenv("GOOGLE_SHEETS_PRIVATE_KEY").replace('\\n', '\n'),
    "client_email": os.getenv("GOOGLE_SHEETS_CLIENT_EMAIL"),
    "client_id": os.getenv("GOOGLE_SHEETS_CLIENT_ID"),
    "auth_uri": os.getenv("GOOGLE_SHEETS_AUTH_URI"),
    "token_uri": os.getenv("GOOGLE_SHEETS_TOKEN_URI"),
    "auth_provider_x509_cert_url": os.getenv("GOOGLE_SHEETS_AUTH_PROVIDER_X509_CERT_URL"),
    "client_x509_cert_url": os.getenv("GOOGLE_SHEETS_CLIENT_X509_CERT_URL"),
    "universe_domain": os.getenv("GOOGLE_SHEETS_UNIVERSE_DOMAIN"),
}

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
def write_to_sheet(shift_closing_date: str, total_paid: str):
    if sheet:
        try:
            sheet.append_row([shift_closing_date, total_paid])
        except Exception as e:
            logging.error(f"Failed to write to Google Sheet: {e}")
            raise
    else:
        raise Exception("Google Sheets is not initialized.")

# 🤖 Telegram handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Send me the POS report or shift handover report, and I’ll log the revenue!")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    RESPONSE_TEXT = "📩 Received message. Checking if I need to process it... if not, I will be quiet."
    await update.message.reply_text(RESPONSE_TEXT)
    logging.info(RESPONSE_TEXT)
    text = update.message.text.strip()

    if text.startswith("[Shift Handover] Shift Handover Report"):
        if "Shift Closing Time" not in text or "Total Paid" not in text:
            await update.message.reply_text("⚠️ The message format is invalid. Please send a valid shift handover report.")
            return
            
        try:
            shift_closing_date, total_paid = process_shift_handover_message(text)
            await update.message.reply_text(f"📅 Date: {shift_closing_date}\n💰 Total Paid: {total_paid}")
            write_to_sheet(shift_closing_date, total_paid)
            await update.message.reply_text("✅ Total Paid logged to Google Sheet.")
            logging.info(f"Logged to sheet: Date={shift_closing_date}, Total Paid={total_paid}")
        except ValueError as e:
            await update.message.reply_text(f"⚠️ {e}")
        except Exception as e:
            logging.error(f"Error processing message: {e}")
            await update.message.reply_text("❌ An error occurred while processing the message.")
    else:
        logging.info("Received a message that does not match the shift handover report format. Skipping.")

# 🚀 Bot setup
def main():
    logging.basicConfig(level=logging.INFO)
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_message))

    app.run_polling()

if __name__ == "__main__":
    main()

if not sheet:
    logging.error("Google Sheets is not initialized. Please check your credentials or permissions.")
