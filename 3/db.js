// db.js — ініціалізація БД та допоміжні запити
const sqlite3 = require("sqlite3").verbose();
const DB_PATH = "./app.db";

function open() {
  return new sqlite3.Database(DB_PATH);
}

function init() {
  const db = open();
  db.serialize(() => {
    db.run(`CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      username TEXT UNIQUE,
      password_hash TEXT
    );`);

    db.run(`CREATE TABLE IF NOT EXISTS tasks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL,
      description TEXT,
      owner_id INTEGER,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (owner_id) REFERENCES users(id)
    );`);
  });
  db.close();
}

module.exports = {
  open,
  init,
};
