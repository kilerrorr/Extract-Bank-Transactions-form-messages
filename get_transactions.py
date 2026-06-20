from flask import Flask, request, jsonify
import re
import csv
from datetime import datetime
import os
import threading
import logging

app = Flask(__name__)

# Silence Flask's default network logs for a cleaner terminal
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

write_lock = threading.Lock()

# ⚠️ EDIT THIS: Set the absolute path where you want your CSV to be saved
CSV_FILE = r"C:\Users\YOUR_USERNAME\Desktop\transactions.csv"

def ensure_file_and_headers():
    """Ensures the file exists and has the correct header row."""
    needs_headers = not os.path.exists(CSV_FILE) or os.path.getsize(CSV_FILE) == 0
        
    if needs_headers:
        try:
            with open(CSV_FILE, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Timestamp", "Raw_Message", "Type", "Amount", "Current_Balance"])
        except PermissionError:
            pass

def calculate_running_balance():
    """Safely grabs the previous balance from the last row of the file."""
    ensure_file_and_headers()
    try:
        with open(CSV_FILE, mode='r', encoding='utf-8') as f:
            rows = [row for row in csv.reader(f) if len(row) >= 5]
            if not rows or rows[-1][0] == "Timestamp":
                return 0.0
            return float(rows[-1][4])
    except Exception:
        return 0.0

def parse_bank_message(text):
    """
    ⚠️ EDIT THIS: Custom parsing logic for your specific bank's SMS format.
    Currently configured to find formats like 'DR 40.17 EGP'
    """
    clean_text = text.replace(',', '').lower()
    
    # Extracts the first floating number found in the text
    amount_match = re.search(r'([0-9]+(?:\.[0-9]+)?)', clean_text)
    amount = float(amount_match.group(1)) if amount_match else 0.0

    tx_type = "UNKNOWN"
    
    # Keywords to determine if money was added or removed
    if re.search(r'\b(cr|received|credited|deposit|inward)\b', clean_text):
        tx_type = "CREDIT"
    elif re.search(r'\b(dr|spent|debited|withdrawn|purchase|outward)\b', clean_text):
        tx_type = "DEBIT"

    return tx_type, amount

@app.route('/transaction', methods=['POST'])
def handle_transaction():
    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({"error": "Invalid payload"}), 400

    raw_message = data['message']
    date_val = data.get('date')
    timestamp = date_val if date_val else datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Thread lock prevents data corruption if messages arrive at the exact same millisecond
    with write_lock:
        tx_type, amount = parse_bank_message(raw_message)
        previous_balance = calculate_running_balance()
        
        if tx_type == "CREDIT":
            new_balance = previous_balance + amount
        elif tx_type == "DEBIT":
            new_balance = previous_balance - amount
        else:
            new_balance = previous_balance

        try:
            ensure_file_and_headers()
            with open(CSV_FILE, mode='a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([timestamp, raw_message.strip(), tx_type, amount, new_balance])
            print(f"Processed: {timestamp} | Type: {tx_type} | Amt: {amount} | Bal: {new_balance}")
        except PermissionError:
            print(f"FAILED: File is locked. Close Excel.")
            return jsonify({"error": "File locked"}), 500
            
    return jsonify({"status": "processed"}), 200

if __name__ == '__main__':
    ensure_file_and_headers()
    # ⚠️ EDIT THIS: Port 5000 is default. Change if needed.
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)