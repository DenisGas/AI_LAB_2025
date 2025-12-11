// server.js
const express = require("express");
const path = require("path");
const bodyParser = require("body-parser");
const cookieParser = require("cookie-parser");
const session = require("express-session");
const bcrypt = require("bcrypt");
const { open, init } = require("./db");

const app = express();
const PORT = process.env.PORT || 3000;

init(); // створити БД/таблиці

app.use(bodyParser.urlencoded({ extended: true }));
app.use(bodyParser.json());
app.use(cookieParser());
app.use(
  session({
    secret: "replace_with_strong_secret", // змініть у продакшені
    resave: false,
    saveUninitialized: false,
    cookie: { maxAge: 24 * 60 * 60 * 1000 }, // 1 день
  })
);

// static
app.use(express.static(path.join(__dirname, "public")));

// ----------------- AUTH HELPERS -----------------
function requireAuth(req, res, next) {
  if (req.session && req.session.user) return next();
  return res.status(401).json({ error: "Unauthorized" });
}

// ----------------- AUTH ROUTES -----------------
// реєстрація
app.post("/api/auth/register", async (req, res) => {
  try {
    const { username, password } = req.body;
    if (!username || !password)
      return res.status(400).json({ error: "username and password required" });

    const hash = await bcrypt.hash(password, 10);
    const db = open();
    db.run(
      "INSERT INTO users (username, password_hash) VALUES (?, ?)",
      [username, hash],
      function (err) {
        db.close();
        if (err) {
          if (err.message.includes("UNIQUE"))
            return res.status(400).json({ error: "username exists" });
          return res.status(500).json({ error: "db error" });
        }
        req.session.user = { id: this.lastID, username };
        return res.json({ ok: true, user: { id: this.lastID, username } });
      }
    );
  } catch (e) {
    return res.status(500).json({ error: "server error" });
  }
});

// логін
app.post("/api/auth/login", (req, res) => {
  const { username, password } = req.body;
  if (!username || !password)
    return res.status(400).json({ error: "username and password required" });

  const db = open();
  db.get(
    "SELECT id, username, password_hash FROM users WHERE username = ?",
    [username],
    async (err, row) => {
      db.close();
      if (err) return res.status(500).json({ error: "db error" });
      if (!row) return res.status(400).json({ error: "invalid credentials" });

      const ok = await bcrypt.compare(password, row.password_hash);
      if (!ok) return res.status(400).json({ error: "invalid credentials" });

      req.session.user = { id: row.id, username: row.username };
      return res.json({ ok: true, user: req.session.user });
    }
  );
});

// логаут
app.post("/api/auth/logout", (req, res) => {
  req.session.destroy(() => res.json({ ok: true }));
});

// отримати поточного користувача
app.get("/api/auth/me", (req, res) => {
  if (req.session && req.session.user)
    return res.json({ user: req.session.user });
  return res.json({ user: null });
});

// ----------------- TASKS API (REST) -----------------
// отримати всі завдання (всі можуть переглядати)
app.get("/api/tasks", (req, res) => {
  const db = open();
  db.all(
    "SELECT t.id, t.title, t.description, t.owner_id, t.created_at, u.username AS owner_username FROM tasks t LEFT JOIN users u ON t.owner_id = u.id ORDER BY t.created_at DESC",
    [],
    (err, rows) => {
      db.close();
      if (err) return res.status(500).json({ error: "db error" });
      return res.json(rows);
    }
  );
});

// створити завдання (тільки авторизовані)
app.post("/api/tasks", requireAuth, (req, res) => {
  const { title, description } = req.body;
  if (!title) return res.status(400).json({ error: "title required" });

  const db = open();
  db.run(
    "INSERT INTO tasks (title, description, owner_id) VALUES (?, ?, ?)",
    [title, description || "", req.session.user.id],
    function (err) {
      db.close();
      if (err) return res.status(500).json({ error: "db error" });
      return res.json({
        id: this.lastID,
        title,
        description,
        owner_id: req.session.user.id,
      });
    }
  );
});

// редагувати (тільки власник)
app.put("/api/tasks/:id", requireAuth, (req, res) => {
  const taskId = parseInt(req.params.id, 10);
  const { title, description } = req.body;
  if (!title) return res.status(400).json({ error: "title required" });

  const db = open();
  // перевіримо власника
  db.get("SELECT owner_id FROM tasks WHERE id = ?", [taskId], (err, row) => {
    if (err) {
      db.close();
      return res.status(500).json({ error: "db error" });
    }
    if (!row) {
      db.close();
      return res.status(404).json({ error: "not found" });
    }
    if (row.owner_id !== req.session.user.id) {
      db.close();
      return res.status(403).json({ error: "forbidden" });
    }

    db.run(
      "UPDATE tasks SET title = ?, description = ? WHERE id = ?",
      [title, description || "", taskId],
      function (e) {
        db.close();
        if (e) return res.status(500).json({ error: "db error" });
        return res.json({ ok: true });
      }
    );
  });
});

// видалити (тільки власник)
app.delete("/api/tasks/:id", requireAuth, (req, res) => {
  const taskId = parseInt(req.params.id, 10);
  const db = open();
  db.get("SELECT owner_id FROM tasks WHERE id = ?", [taskId], (err, row) => {
    if (err) {
      db.close();
      return res.status(500).json({ error: "db error" });
    }
    if (!row) {
      db.close();
      return res.status(404).json({ error: "not found" });
    }
    if (row.owner_id !== req.session.user.id) {
      db.close();
      return res.status(403).json({ error: "forbidden" });
    }

    db.run("DELETE FROM tasks WHERE id = ?", [taskId], function (e) {
      db.close();
      if (e) return res.status(500).json({ error: "db error" });
      return res.json({ ok: true });
    });
  });
});

// ----------------- WEB PAGES (статичні у public/) -----------------
app.get("/", (req, res) =>
  res.sendFile(path.join(__dirname, "public", "index.html"))
);
app.get("/about", (req, res) =>
  res.sendFile(path.join(__dirname, "public", "about.html"))
);
app.get("/form", (req, res) =>
  res.sendFile(path.join(__dirname, "public", "form.html"))
);
app.get("/tasks", (req, res) =>
  res.sendFile(path.join(__dirname, "public", "tasks.html"))
);
app.get("/login", (req, res) =>
  res.sendFile(path.join(__dirname, "public", "login.html"))
);
app.get("/register", (req, res) =>
  res.sendFile(path.join(__dirname, "public", "register.html"))
);

app.listen(PORT, () =>
  console.log(`Server started on http://localhost:${PORT}`)
);
