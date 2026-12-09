import sqlite3
from flask import Flask, request, redirect, session
from datetime import date

app = Flask(__name__)
app.secret_key = "bunna-bank-jimma-2026"

BRANCHES = ["JIMMA","GAMBELLA","NEKEMTE","ASSOSA","GHIMBI","ANGER GUTEE","BONGA","NEJO","NEWLAND","ABAJIFAR","MIZAN TEFERI","TEPPI","METU","BEDELLE","AGARO","METTI","AMAN","HERMATA","Limmu","ABAMEGAL","GESHA","CHORA","DIMA"]

KPIS = [
    "1. Deposit Mobilization (Birr)",
    "2. Customer Base (Number)",
    "3. Mobile Banking (Number)",
    "4. Quality Merchants (Number)",
    "5. DFS Disbursement (Birr)",
    "6. DFS Collection (Birr)",
    "7. FCY (USD)"
]

def db():
    con = sqlite3.connect("bunna_jimma.db")
    con.execute("CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY, branch TEXT, date TEXT, kpi TEXT, value REAL)")
    return con

@app.route("/", methods=["GET","POST"])
def login():
    if request.method=="POST":
        u=request.form["user"].strip().lower()
        p=request.form["pw"].strip()
        if u=="director" and p=="jimma123":
            session["user"]="DIRECTOR"; return redirect("/director")
        for b in BRANCHES:
            if u==b.lower().replace(" ","") and p=="1234":
                session["user"]=b; return redirect("/report")
        return "Wrong login! <a href='/'>Try Again</a>"
    return """
    <h2 style='text-align:center'>🏦 BUNNA BANK<br>JIMMA DISTRICT<br>Daily Performance App</h2>
    <form method='post' style='max-width:350px;margin:auto'>
    <input name='user' placeholder='Username' style='width:100%;padding:12px;margin:5px'><br>
    <input name='pw' type='password' placeholder='Password' style='width:100%;padding:12px;margin:5px'><br>
    <button style='width:100%;padding:12px;background:#0b5ed7;color:white;border:none;font-size:16px'>LOGIN</button>
    </form>
    <p style='text-align:center'>Manager: username = branch name, password = 1234<br>Example: agaro / 1234<br>Director: director / jimma123</p>
    """

@app.route("/report", methods=["GET","POST"])
def report():
    if "user" not in session or session.get("user")=="DIRECTOR": return redirect("/")
    branch=session["user"]; today=str(date.today())
    if request.method=="POST":
        con=db()
        for k in KPIS:
            v=request.form.get(k,0) or 0
            con.execute("DELETE FROM reports WHERE branch=? AND date=? AND kpi=?", (branch,today,k))
            con.execute("INSERT INTO reports(branch,date,kpi,value) VALUES(?,?,?,?)", (branch,today,k,float(v)))
        con.commit(); con.close()
        return f"<h2>✅ Saved! {branch} - {today}</h2><p>Thank you, your performance is sent to Director.</p><a href='/report'>Edit Again</a> | <a href='/logout'>Logout</a>"
    con=db(); rows=con.execute("SELECT kpi,value FROM reports WHERE branch=? AND date=?", (branch,today)).fetchall(); con.close()
    d=dict(rows)
    inputs="".join([f"<label><b>{k}</b></label><input name='{k}' type='number' step='any' value='{d.get(k,0)}' style='width:100%;padding:10px;margin:5px'><br>" for k in KPIS])
    return f"<h2>🏦 BUNNA BANK - {branch}<br>Daily Report - {today}</h2><form method='post' style='max-width:500px'>{inputs}<button style='width:100%;padding:14px;background:green;color:white;font-size:16px'>SAVE TODAY'S PERFORMANCE</button></form><br><a href='/logout'>Logout</a>"

@app.route("/director")
def director():
    if session.get("user")!="DIRECTOR": return redirect("/")
    today=str(date.today()); con=db()
    totals=con.execute("SELECT kpi, SUM(value) FROM reports WHERE date=? GROUP BY kpi", (today,)).fetchall()
    allrows=con.execute("SELECT branch,kpi,value FROM reports WHERE date=? ORDER BY branch", (today,)).fetchall()
    con.close()
    branches_reported=sorted(set([r[0] for r in allrows]))
    missing=[b for b in BRANCHES if b not in branches_reported]
    html=f"<h2>📊 BUNNA BANK - JIMMA DISTRICT TOTAL - {today}</h2><h3>Reported: {len(branches_reported)}/23 | Missing: {', '.join(missing) if missing else 'None - All Reported ✅'}</h3><table border=1 cellpadding=8><tr><th>KPI</th><th>DISTRICT TOTAL TODAY</th></tr>"
    for k,v in totals: html+=f"<tr><td>{k}</td><td><b>{v:,.0f}</b></td></tr>"
    html+="<table><h3>Branch Details</h3><table border=1 cellpadding=8><tr><th>Branch</th><th>KPI</th><th>Value</th></tr>"
    for b,k,v in allrows: html+=f"<tr><td>{b}</td><td>{k}</td><td>{v:,.0f}</td></tr>"
    html+="</table><br><a href='/logout'>Logout</a>"
    return html

@app.route("/logout")
def logout():
    session.clear(); return redirect("/")

if __name__=="__main__":
    app.run(host="0.0.0.0", port=10000)