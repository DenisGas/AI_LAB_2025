import sqlite3

def init_flats_db():
    conn = sqlite3.connect("flats.db")
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS flats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price INTEGER
    );
    """)
    conn.commit()
    conn.close()

def insert_test_flats():
    conn = sqlite3.connect("flats.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM flats")
    flats = [
        ("1-кімнатна, Лук'янівка", 900000),
        ("2-кімнатна, Оболонь", 1250000),
        ("Гарсон'єра, Центр", 1500000),
        ("1-кімнатна, Позняки", 1100000),
        ("Студія, Соляні (ЗА МІСЯЦЬ)", 7000),
    ]
    cur.executemany("INSERT INTO flats(name, price) VALUES (?,?)", flats)
    conn.commit()
    conn.close()

def get_flats_by_budget(budget):
    conn = sqlite3.connect("flats.db")
    cur = conn.cursor()
    cur.execute("SELECT name, price FROM flats WHERE price <= ? ORDER BY price DESC LIMIT 3", (budget,))
    flats = cur.fetchall()
    conn.close()
    return flats
def get_flats_by_budget_usd(budget_usd, usd_to_uah_rate):
    budget_uah = budget_usd * usd_to_uah_rate
    conn = sqlite3.connect("flats.db")
    cur = conn.cursor()
    cur.execute("SELECT name, price FROM flats WHERE price <= ? ORDER BY price DESC LIMIT 3", (budget_uah,))
    flats = cur.fetchall()
    conn.close()
    # конвертуємо ціни назад в USD
    flats_usd = [(name, int(price / usd_to_uah_rate)) for name, price in flats]
    return flats_usd
