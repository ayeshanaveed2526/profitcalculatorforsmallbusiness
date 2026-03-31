from flask import Flask, render_template, request, jsonify, send_file
import sqlite3
import pandas as pd
from datetime import datetime
import os

app = Flask(__name__)

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            package_name TEXT,
            package_contents TEXT,
            box_cost REAL,
            decoration_cost REAL,
            delivery_cost REAL,
            original_price REAL,
            market_price REAL,
            selling_price REAL,
            total_cost REAL,
            profit REAL,
            date TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# ---------------- HOME ----------------
@app.route('/')
def index():
    return render_template('index.html')

# ---------------- ADD SALE ----------------
@app.route('/add', methods=['POST'])
def add_sale():
    data = request.json

    package_name = data['package_name']
    package_contents = data['package_contents']
    box = float(data['box_cost'])
    deco = float(data['decoration_cost'])
    delivery = float(data['delivery_cost'])
    original = float(data['original_price'])
    market = float(data['market_price'])
    sell = float(data['selling_price'])

    total_cost = box + deco + delivery
    profit = sell - total_cost
    date = datetime.now().strftime("%Y-%m-%d")

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO sales (package_name, package_contents, box_cost, decoration_cost, delivery_cost, 
                          original_price, market_price, selling_price, total_cost, profit, date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (package_name, package_contents, box, deco, delivery, original, market, sell, total_cost, profit, date))
    conn.commit()
    conn.close()

    return jsonify({"message": "Sale Added"})

# ---------------- GET DATA ----------------
@app.route('/data')
def get_data():
    conn = sqlite3.connect('database.db')
    df = pd.read_sql_query("SELECT * FROM sales", conn)
    conn.close()

    total_revenue = df['selling_price'].sum() if not df.empty else 0
    total_profit = df['profit'].sum() if not df.empty else 0

    return jsonify({
        "sales": df.to_dict(orient='records'),
        "total_revenue": total_revenue,
        "total_profit": total_profit
    })

# ---------------- EXPORT TO EXCEL ----------------
@app.route('/export')
def export_excel():
    conn = sqlite3.connect('database.db')
    df = pd.read_sql_query("SELECT * FROM sales", conn)
    conn.close()

    file_path = "sales_report.xlsx"
    df.to_excel(file_path, index=False)

    return send_file(file_path, as_attachment=True)

# ---------------- BREAK EVEN ----------------
@app.route('/breakeven', methods=['POST'])
def breakeven():
    data = request.json
    fixed_cost = float(data['fixed_cost'])
    price = float(data['selling_price'])
    variable = float(data['variable_cost'])

    contribution = price - variable
    units = fixed_cost / contribution if contribution != 0 else 0

    return jsonify({"units_needed": round(units, 2)})

if __name__ == '__main__':
    app.run(debug=True)