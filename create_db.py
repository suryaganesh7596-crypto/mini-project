import sqlite3

conn = sqlite3.connect("database.db")
cur = conn.cursor()

# USERS
cur.execute("""
CREATE TABLE IF NOT EXISTS results(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT,
    result TEXT
)
""")
# FEEDBACK
cur.execute("""
CREATE TABLE IF NOT EXISTS feedback(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    message TEXT
)
""")

# RESULTS ⭐ (NEW FIX)
cur.execute("""
CREATE TABLE IF NOT EXISTS results(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT,
    result TEXT
)
""")

conn.commit()
conn.close()

print("All tables created successfully")