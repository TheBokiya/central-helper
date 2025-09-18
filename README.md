# Central Helper Bot

A Telegram bot that processes shift handover reports, extracts key data (e.g., shift closing date and total paid), and logs the data to a Google Sheet.

## Features
- Extracts the **shift closing date** and **total paid** from shift handover reports.
- Logs the extracted data to a Google Sheet.
- Provides error handling for invalid message formats and Google Sheets connectivity issues.

## Requirements
- Python 3.10 or higher
- A Telegram bot token
- Google Sheets API credentials

## Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/your-username/central-helper-bot.git
   cd central-helper-bot