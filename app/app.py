
import sqlite3
from flask import Flask, request, Response

app = Flask(__name__)

DATABASE = "app/app.db"


def initialize_database():
    connection = sqlite3.connect(DATABASE)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL
        )
    """)

    count = connection.execute(
        "SELECT COUNT(*) FROM products"
    ).fetchone()[0]

    if count == 0:
        products = [
            ("Laptop", "Electronics"),
            ("Keyboard", "Accessories"),
            ("Monitor", "Electronics"),
            ("Mouse", "Accessories")
        ]

        connection.executemany(
            "INSERT INTO products (name, category) VALUES (?, ?)",
            products
        )

    connection.commit()
    connection.close()


@app.route("/")
def home():
    return """
    <h1>Application Security Testing Lab</h1>
    <p>Welcome to our deliberately vulnerable application.</p>
    <ul>
        <li><a href="/search?q=laptop">Search products</a></li>
        <li><a href="/hello?name=developer">Greeting endpoint</a></li>
    </ul>
    """


# Intentionally vulnerable: SQL Injection
@app.route("/search")
def search():
    query = request.args.get("q", "")

    connection = sqlite3.connect(DATABASE)

    sql = f"SELECT * FROM products WHERE name LIKE '%{query}%'"

    results = connection.execute(sql).fetchall()

    connection.close()

    return Response(
        "<h2>Search Results</h2>" +
        "".join(f"<p>{row[1]} - {row[2]}</p>" for row in results),
        mimetype="text/html"
    )


# Intentionally vulnerable: Cross-Site Scripting (XSS)
@app.route("/hello")
def hello():
    name = request.args.get("name", "developer")

    return Response(
        f"<h2>Hello, {name}!</h2>",
        mimetype="text/html"
    )


if __name__ == "__main__":
    initialize_database()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
