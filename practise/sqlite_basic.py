import sqlite3

conn = sqlite3.connect("practise/sqlite_basic.db")
conn.execute("CREATE TABLE IF NOT EXISTS movies (title TEXT PRIMARY KEY, year INTEGER)")
conn.execute("INSERT INTO movies VALUES (?, ?)", ("Inception", 2010))
conn.execute("INSERT INTO movies VALUES (?, ?)", ("The Dark Knight", 2008))
conn.execute("INSERT INTO movies VALUES (?, ?)", ("Interstellar", 2014))
conn.commit()

rows = conn.execute("SELECT * FROM movies WHERE year > ?", (2009,)).fetchall()
print(rows)
conn.close()