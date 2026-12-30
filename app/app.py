import hashlib, logging, os, sqlite3
from flask import Flask, request, session, redirect, jsonify, render_template_string, g
from itsdangerous import URLSafeSerializer, BadSignature

app = Flask(__name__)
app.secret_key = "cs501-secret"  # intentional: hardcoded secret
tokens = URLSafeSerializer(app.secret_key)  # intentional: tokens never expire
DB = "/data/lab.db"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s",
    handlers=[logging.FileHandler("/data/app.log"), logging.StreamHandler()])

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close(_):
    if "db" in g:
        g.db.close()

@app.after_request
def log(r):
    logging.info("ip=%s method=%s path=%r status=%s user=%s",
        request.headers.get("X-Real-IP"), request.method,
        request.full_path, r.status_code, session.get("uid", g.get("uid")))
    return r

def md5(p):  # intentional: weak password hashing
    return hashlib.md5(p.encode()).hexdigest()

def check(username, password):  # intentional: no rate limit or lockout
    return db().execute("SELECT * FROM users WHERE username=? AND password=?",
        (username, md5(password))).fetchone()

def create_user(username, password, role="borrower"):
    if not username or not password:
        return False
    try:
        cur = db().execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",
            (username, md5(password), role))
        db().execute("INSERT INTO borrowers(user_id,full_name,notes) VALUES(?,?,'')",
            (cur.lastrowid, username))
        db().commit()
        return True
    except sqlite3.IntegrityError:
        return False

FORM = """<h2>{{title}}</h2><form method=post>
<input name=username placeholder=username> <input name=password type=password placeholder=password>
<button>{{title}}</button></form><p>{{msg}}</p>"""

@app.get("/")
def home():
    return '<h1>CS-501 STAGING (vulnerable lab)</h1><a href=/register>Register</a> <a href=/login>Login</a>'

@app.route("/register", methods=["GET", "POST"])
def register():
    msg = ""
    if request.method == "POST":
        if create_user(request.form.get("username"), request.form.get("password")):
            return redirect("/login")
        msg = "Could not register"
    return render_template_string(FORM, title="Register", msg=msg)

@app.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        u = check(request.form.get("username", ""), request.form.get("password", ""))
        if u:
            session.update(uid=u["id"], role=u["role"])
            return redirect("/borrowers")
        msg = "Invalid login"
    return render_template_string(FORM, title="Login", msg=msg)

@app.get("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.get("/borrowers")
def borrowers():
    if "uid" not in session:
        return redirect("/login")
    q = request.args.get("q", "")
    sql = f"SELECT id, full_name FROM borrowers WHERE full_name LIKE '%{q}%'"  # intentional: SQL injection
    if session["role"] != "officer":
        sql += f" AND user_id={int(session['uid'])}"
    rows = db().execute(sql + " LIMIT 50").fetchall()
    return render_template_string("""<h2>Borrowers</h2><a href=/logout>Logout</a>
<form><input name=q value="{{q}}"><button>Search</button></form>
<ul>{% for r in rows %}<li><a href=/borrowers/{{r.id}}>{{r.full_name}}</a></li>{% endfor %}</ul>""",
        rows=rows, q=q)

@app.route("/borrowers/<int:bid>", methods=["GET", "POST"])
def borrower(bid):
    if "uid" not in session:
        return redirect("/login")
    # intentional: no ownership check, no CSRF protection
    if request.method == "POST":
        db().execute("UPDATE borrowers SET notes=? WHERE id=?", (request.form.get("notes", ""), bid))
        db().commit()
    b = db().execute("SELECT * FROM borrowers WHERE id=?", (bid,)).fetchone()
    if not b:
        return "Not found", 404
    # intentional: stored XSS (notes marked safe)
    return render_template_string("""<a href=/borrowers>Back</a><h2>{{b.full_name}}</h2>
<p>CNIC: {{b.cnic}}<br>IBAN: {{b.iban}}<br>Outstanding: {{b.outstanding}}</p>
<p>Notes: {{b.notes|safe}}</p>
<form method=post><textarea name=notes>{{b.notes}}</textarea><button>Save</button></form>""", b=b)

@app.post("/api/register")
def api_register():
    d = request.get_json(silent=True) or {}
    ok = create_user(d.get("username"), d.get("password"), d.get("role", "borrower"))  # intentional: mass assignment
    return jsonify(ok=ok), 201 if ok else 400

@app.post("/api/login")
def api_login():
    d = request.get_json(silent=True) or {}
    u = check(str(d.get("username", "")), str(d.get("password", "")))
    if not u:
        return jsonify(error="invalid login"), 401
    return jsonify(token=tokens.dumps({"uid": u["id"]}))

def token_uid():
    try:
        g.uid = tokens.loads(request.headers.get("Authorization", "").removeprefix("Bearer "))["uid"]
        return g.uid
    except BadSignature:
        return None

@app.get("/api/me")
def me():
    uid = token_uid()
    if not uid:
        return jsonify(error="unauthorised"), 401
    b = db().execute("SELECT * FROM borrowers WHERE user_id=?", (uid,)).fetchone()
    return jsonify(dict(b) if b else {})

@app.get("/api/borrowers/<int:bid>")
def api_borrower(bid):
    if not token_uid():
        return jsonify(error="unauthorised"), 401
    b = db().execute("SELECT * FROM borrowers WHERE id=?", (bid,)).fetchone()  # intentional: IDOR
    if not b:
        return jsonify(error="not found"), 404
    history = db().execute("SELECT month, amount, status FROM repayments WHERE borrower_id=?", (bid,))
    return jsonify({**dict(b), "repayments": [dict(r) for r in history]})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)  # debug stays off
