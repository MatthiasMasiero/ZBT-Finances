from flask import Flask, render_template, request, jsonify, session
import pandas as pd
import os
from datetime import datetime
from werkzeug.utils import secure_filename
import json

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'csv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def parse_csv(filepath):
    """Parse CSV file and return transactions as a list of dictionaries"""
    try:
        # Try common CSV formats
        df = pd.read_csv(filepath)

        # Standardize column names (handle various bank formats)
        column_mapping = {
            'date': ['Date', 'Transaction Date', 'Posting Date', 'date'],
            'description': ['Description', 'Memo', 'Transaction Description', 'description'],
            'amount': ['Amount', 'Transaction Amount', 'Debit', 'amount'],
            'balance': ['Balance', 'Running Balance', 'balance']
        }

        # Rename columns to standard format
        for standard_name, possible_names in column_mapping.items():
            for col in df.columns:
                if col in possible_names:
                    df.rename(columns={col: standard_name}, inplace=True)
                    break

        # Convert to list of dictionaries
        transactions = df.to_dict('records')
        return transactions
    except Exception as e:
        print(f"Error parsing CSV: {e}")
        return []

def match_transactions_to_events(transactions, events):
    """Match bank transactions with user-defined events"""
    breakdown = {
        'matched': [],
        'unmatched': [],
        'total_matched': 0,
        'total_unmatched': 0,
        'event_totals': {}
    }

    # Initialize event totals
    for event in events:
        breakdown['event_totals'][event['name']] = 0

    for transaction in transactions:
        matched = False
        desc = str(transaction.get('description', '')).lower()
        amount = float(transaction.get('amount', 0))

        # Try to match with events by store name
        for event in events:
            store = event.get('store', '').lower()
            if store and store in desc:
                breakdown['matched'].append({
                    'transaction': transaction,
                    'event': event['name'],
                    'amount': amount
                })
                breakdown['total_matched'] += abs(amount)
                breakdown['event_totals'][event['name']] += abs(amount)
                matched = True
                break

        if not matched:
            breakdown['unmatched'].append({
                'transaction': transaction,
                'amount': amount
            })
            breakdown['total_unmatched'] += abs(amount)

    return breakdown

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Parse the CSV
        transactions = parse_csv(filepath)

        # Store in session
        session['transactions'] = transactions

        return jsonify({
            'success': True,
            'message': f'File uploaded successfully. Found {len(transactions)} transactions.',
            'transactions': transactions
        })

    return jsonify({'error': 'Invalid file type. Please upload a CSV file.'}), 400

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    events = data.get('events', [])

    if 'transactions' not in session:
        return jsonify({'error': 'Please upload a bank statement first'}), 400

    transactions = session['transactions']
    breakdown = match_transactions_to_events(transactions, events)

    return jsonify(breakdown)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
