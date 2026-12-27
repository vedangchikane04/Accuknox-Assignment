
import requests
import sqlite3

data = requests.get("https://openlibrary.org/search.json?q=python&limit=5").json()

db = sqlite3.connect("books.db")
cur = db.cursor()

cur.execute("CREATE TABLE IF NOT EXISTS books (title TEXT, author TEXT, year INTEGER)")
cur.execute("DELETE FROM books")

for b in data["docs"]:
    cur.execute("INSERT INTO books VALUES (?, ?, ?)",
                (b.get("title"), b.get("author_name", ["Unknown"])[0],
                 b.get("first_publish_year")))

db.commit()

cur.execute("SELECT * FROM books")
for row in cur.fetchall():
    print(row)

db.close()
