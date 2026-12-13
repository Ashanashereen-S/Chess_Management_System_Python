from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB = Path(__file__).with_name("chess.db")

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS players(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            rating INTEGER DEFAULT 1000,
            joined_on TEXT DEFAULT CURRENT_DATE
        );
        CREATE TABLE IF NOT EXISTS tournaments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            venue TEXT,
            start_date TEXT,
            end_date TEXT,
            status TEXT DEFAULT 'Upcoming'
        );
        CREATE TABLE IF NOT EXISTS matches(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tournament_id INTEGER,
            white_player INTEGER,
            black_player INTEGER,
            match_date TEXT,
            result TEXT DEFAULT 'Pending',
            FOREIGN KEY(tournament_id) REFERENCES tournaments(id),
            FOREIGN KEY(white_player) REFERENCES players(id),
            FOREIGN KEY(black_player) REFERENCES players(id)
        );
        """)
        if not con.execute("SELECT id FROM users WHERE username='admin'").fetchone():
            con.execute("INSERT INTO users(username,password) VALUES(?,?)",
                        ("admin", generate_password_hash("admin123")))
        if not con.execute("SELECT id FROM players").fetchone():
            con.executemany("INSERT INTO players(name,email,rating) VALUES(?,?,?)", [
                ("Arun Kumar","arun@example.com",1450),
                ("Priya S","priya@example.com",1320),
                ("Karthik R","karthik@example.com",1580)
            ])
        if not con.execute("SELECT id FROM tournaments").fetchone():
            con.execute("INSERT INTO tournaments(name,venue,start_date,end_date,status) VALUES(?,?,?,?,?)",
                        ("College Chess Championship","Main Hall","2026-12-20","2026-12-21","Upcoming"))

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username","").strip()
        password = request.form.get("password","")
        with connect() as con:
            user = con.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    with connect() as con:
        stats = {
            "players": con.execute("SELECT COUNT(*) FROM players").fetchone()[0],
            "tournaments": con.execute("SELECT COUNT(*) FROM tournaments").fetchone()[0],
            "matches": con.execute("SELECT COUNT(*) FROM matches").fetchone()[0],
            "pending": con.execute("SELECT COUNT(*) FROM matches WHERE result='Pending'").fetchone()[0]
        }
        upcoming = con.execute("SELECT * FROM tournaments ORDER BY start_date LIMIT 5").fetchall()
    return render_template("dashboard.html", stats=stats, upcoming=upcoming)

@app.route("/players")
@login_required
def players():
    with connect() as con:
        rows = con.execute("SELECT * FROM players ORDER BY id DESC").fetchall()
    return render_template("players.html", players=rows)

@app.route("/players/add", methods=["POST"])
@login_required
def add_player():
    name = request.form.get("name","").strip()
    if not name:
        flash("Player name is required.", "error")
    else:
        with connect() as con:
            con.execute("INSERT INTO players(name,email,phone,rating) VALUES(?,?,?,?)",
                        (name, request.form.get("email"), request.form.get("phone"),
                         request.form.get("rating") or 1000))
        flash("Player added successfully.", "success")
    return redirect(url_for("players"))

@app.route("/players/delete/<int:player_id>", methods=["POST"])
@login_required
def delete_player(player_id):
    with connect() as con:
        con.execute("DELETE FROM players WHERE id=?", (player_id,))
    flash("Player deleted.", "success")
    return redirect(url_for("players"))

@app.route("/tournaments")
@login_required
def tournaments():
    with connect() as con:
        rows = con.execute("SELECT * FROM tournaments ORDER BY start_date DESC").fetchall()
    return render_template("tournaments.html", tournaments=rows)

@app.route("/tournaments/add", methods=["POST"])
@login_required
def add_tournament():
    name = request.form.get("name","").strip()
    if not name:
        flash("Tournament name is required.", "error")
    else:
        with connect() as con:
            con.execute("""INSERT INTO tournaments(name,venue,start_date,end_date,status)
                           VALUES(?,?,?,?,?)""",
                        (name, request.form.get("venue"), request.form.get("start_date"),
                         request.form.get("end_date"), request.form.get("status") or "Upcoming"))
        flash("Tournament created.", "success")
    return redirect(url_for("tournaments"))

@app.route("/tournaments/delete/<int:tournament_id>", methods=["POST"])
@login_required
def delete_tournament(tournament_id):
    with connect() as con:
        con.execute("DELETE FROM tournaments WHERE id=?", (tournament_id,))
    flash("Tournament deleted.", "success")
    return redirect(url_for("tournaments"))

@app.route("/matches")
@login_required
def matches():
    with connect() as con:
        rows = con.execute("""
        SELECT m.*, t.name AS tournament,
               p1.name AS white_name, p2.name AS black_name
        FROM matches m
        LEFT JOIN tournaments t ON t.id=m.tournament_id
        LEFT JOIN players p1 ON p1.id=m.white_player
        LEFT JOIN players p2 ON p2.id=m.black_player
        ORDER BY m.match_date DESC, m.id DESC
        """).fetchall()
        players_list = con.execute("SELECT * FROM players ORDER BY name").fetchall()
        tournament_list = con.execute("SELECT * FROM tournaments ORDER BY name").fetchall()
    return render_template("matches.html", matches=rows, players=players_list, tournaments=tournament_list)

@app.route("/matches/add", methods=["POST"])
@login_required
def add_match():
    white = request.form.get("white_player")
    black = request.form.get("black_player")
    if not white or not black or white == black:
        flash("Select two different players.", "error")
    else:
        with connect() as con:
            con.execute("""INSERT INTO matches(tournament_id,white_player,black_player,match_date,result)
                           VALUES(?,?,?,?,?)""",
                        (request.form.get("tournament_id") or None, white, black,
                         request.form.get("match_date"), request.form.get("result") or "Pending"))
        flash("Match scheduled.", "success")
    return redirect(url_for("matches"))

@app.route("/matches/result/<int:match_id>", methods=["POST"])
@login_required
def update_result(match_id):
    result = request.form.get("result")
    if result not in ["White wins","Black wins","Draw","Pending"]:
        flash("Invalid result.", "error")
    else:
        with connect() as con:
            con.execute("UPDATE matches SET result=? WHERE id=?", (result, match_id))
        flash("Match result updated.", "success")
    return redirect(url_for("matches"))

@app.route("/matches/delete/<int:match_id>", methods=["POST"])
@login_required
def delete_match(match_id):
    with connect() as con:
        con.execute("DELETE FROM matches WHERE id=?", (match_id,))
    flash("Match deleted.", "success")
    return redirect(url_for("matches"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
