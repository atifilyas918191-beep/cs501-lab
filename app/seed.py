import os, random, sqlite3
from hashlib import md5

DB = "/data/lab.db"
if os.path.exists(DB):
    raise SystemExit(0)

random.seed(501)
c = sqlite3.connect(DB)
c.executescript("""
CREATE TABLE users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, role TEXT);
CREATE TABLE borrowers(id INTEGER PRIMARY KEY, user_id INTEGER, full_name TEXT, cnic TEXT,
  phone TEXT, iban TEXT, outstanding INTEGER, notes TEXT);
CREATE TABLE repayments(borrower_id INTEGER, month TEXT, amount INTEGER, status TEXT);
""")

for name, pw, role in [("alice", "Alice123!", "borrower"), ("bob", "Bob123!", "borrower"),
                       ("officer", "Officer123!", "officer")]:
    c.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",
              (name, md5(pw.encode()).hexdigest(), role))

first = ["Ali", "Sara", "Usman", "Hina", "Bilal", "Ayesha", "Hamza", "Noor"]
last = ["Testwala", "Sample", "Demo", "Fictional"]

for i in range(1, 501):
    uid = i if i <= 2 else None  # alice owns record 1, bob owns record 2
    c.execute("INSERT INTO borrowers VALUES(?,?,?,?,?,?,?,?)", (
        i, uid, f"{random.choice(first)} {random.choice(last)}", f"00000-{i:07d}-0",
        f"0000-{i:07d}", f"PK00FAKE{i:016d}", random.randrange(0, 200000, 500), ""))
    for m in ("2026-09", "2026-10", "2026-11"):
        c.execute("INSERT INTO repayments VALUES(?,?,?,?)",
                  (i, m, random.randrange(2000, 15000, 500), random.choice(["paid", "paid", "late"])))
c.commit()
