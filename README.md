# ZBT Finance Tracker

A web application to track weekly events and match them with bank transactions.

## Quick Start

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python app.py
```

### 3. Open in Browser
Go to: http://localhost:5000

## Testing with Sample Data

1. **Upload the sample CSV file**: Use the included `sample_bank_statement.csv`
2. **Add some events** that match the stores in the sample:
   - Event: "Rush Dinner" → Store: "Chipotle"
   - Event: "House Supplies" → Store: "Walmart"
   - Event: "Social Event" → Store: "Pizza Hut"
3. **Click "Analyze Finances"** to see the breakdown

## Using Your Own Bank Data

Export your bank transactions as CSV from your bank's website, then upload it. The app supports common formats with these columns:
- Date
- Description
- Amount
- Balance

## Troubleshooting

- Make sure Python 3.7+ is installed
- If port 5000 is busy, change the port in `app.py`
- Check that all files are in the correct directories
