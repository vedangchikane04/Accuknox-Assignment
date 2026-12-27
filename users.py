import csv
import sqlite3

users_db = sqlite3.connect("users.db")
cur = users_db.cursor()

cur.execute("CREATE TABLE IF NOT EXISTS users (name TEXT, email TEXT)")
cur.execute("DELETE FROM users")

with open("users.csv", "r") as file:
    data = csv.reader(file)
    next(data)

    for row in data:
        cur.execute("INSERT INTO users VALUES (?, ?)", row)

users_db.commit()

cur.execute("SELECT * FROM users")
for row in cur.fetchall():
    print(row)

users_db.close()
