from flask import Flask, request, jsonify
import re
import csv
from datetime import datetime
import os
import traceback
import threading

app = Flask(__name__)

import logging
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)
# The Traffic Light
write_lock = threading.Lock()

# Absolute path to your exact file
CSV_FILE = r"C:\Users\ysfso\OneDrive\Desktop\gpa calc\transactions.csv"

def ensure_file_and_headers():
    needs_headers = False
    if not os.path.exists(CSV_FILE):
        needs_headers = True
    elif os.path.getsize(CSV_FILE) == 0:
        needs_headers = True
        
    if needs_headers:
        try:
            with open(CSV_FILE, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Timestamp", "Raw_Message", "Type", "Amount", "Current_Balance"])
        except PermissionError:
            pass

def calculate_running_balance():
    ensure_file_and_headers()
    balance = 0.0
    try:
        with open(CSV_FILE, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or "Amount" not in reader.fieldnames:
                return 0.0
            for row in reader:
                try:
                    amt = float(row.get("Amount", 0))
                    if row.get("Type") == "CREDIT":
                        balance += amt
                    elif row.get("Type") == "DEBIT":
                        balance -= amt
                except ValueError:
                    continue
    except Exception:
        pass
    return balance

def parse_bank_message(text):
    clean_text = text.replace(',', '').lower()
    amount_match = re.search(r'([0-9]+(?:\.[0-9]+)?)', clean_text)
    amount = float(amount_match.group(1)) if amount_match else 0.0

    tx_type = "UNKNOWN"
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
    timestamp = data.get('date', datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    # Put the calculation and saving inside the thread lock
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
            print(f"FAILED: Excel is open. Could not save message from {timestamp}")
            return jsonify({"error": "File locked"}), 500
            
    return jsonify({"status": "processed"}), 200

if __name__ == '__main__':
    ensure_file_and_headers()
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)