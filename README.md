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
   ```
2. **Set Up a Virtual Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. **Install the Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the Bot**
   ```bash
   python centralHelper.py
   ```

## Usage

To use the bot, simply send a message containing the shift handover report in the following format:

```
[Shift Handover] Shift Handover Report
Shift Closing Time: DD/MM/YYYY HH:MM:SS
Total Paid: X,XXX.XX
```

The bot will extract the **Shift Closing Time** and **Total Paid** values and log them to the Google Sheet.

## Example

Given the following shift handover report:

```
[Shift Handover] Shift Handover Report
Shift Closing Time: 14/09/2025 16:07:57
Total Paid: 235,215
```

The bot will extract:

- **Shift Closing Time**: 14/09/2025 16:07:57
- **Total Paid**: 235,215

And log this data to the connected Google Sheet.

## File Structure

The project has the following file structure:

```
central-helper-bot/
├── [centralHelper.py](http://_vscodecontentref_/1)       # Main bot script
├── [config.json](http://_vscodecontentref_/2)            # Configuration file (not included in the repo)
├── [requirements.txt](http://_vscodecontentref_/3)       # Python dependencies
├── [README.md](http://_vscodecontentref_/4)              # Project documentation
└── .gitignore             # Git ignore file
```
