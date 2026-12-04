from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "coffee.db")

def create_database():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS votes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            coffee TEXT NOT NULL,
            rating INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()

create_database()

coffees = [
    "Cappuccino",
    "Latte",
    "Espresso",
    "Mocha",
    "Americano"
]

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        coffee = request.form.get("coffee")
        rating = request.form.get("rating", type=int)

        if coffee in coffees and rating in range(1, 6):
            conn = sqlite3.connect(DB_PATH)
            conn.execute(
                "INSERT INTO votes (coffee, rating) VALUES (?, ?)",
                (coffee, rating)
            )
            conn.commit()
            conn.close()

        return redirect(url_for("home"))

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    results = {}

    for coffee in coffees:
        cursor.execute(
            "SELECT AVG(rating), COUNT(*) FROM votes WHERE coffee = ?",
            (coffee,)
        )
        average, count = cursor.fetchone()

        results[coffee] = {
            "average": round(average, 1) if average else 0,
            "count": count
        }

    conn.close()

    return render_template(
        "index.html",
        coffees=coffees,
        results=results
    )

if __name__ == "__main__":
    app.run(debug=True)
