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

STYLE = """
<style>
body{font-family:Arial,sans-serif;background:#f2f4f7;margin:0;padding:0}
.header{background:#006233;color:white;padding:22px 15px;text-align:center;border-bottom:5px solid #FFC72C}
.header h1{margin:0;font-size:24px}
.header p{margin:5px 0 0;color:#FFC72C;font-weight:bold}
.card{background:white;max-width:520px;margin:20px auto;padding:20px;border-radius:14px;box-shadow:0 4px 12px rgba(0,0,0,0.1)}
input{width:100%;padding:13px;margin:8px 0;border:1px solid #ddd;border-radius:8px;font-size:16px;box-sizing:border-box}
button{width:100%;padding:14px;background:#006233;color:white;border:none;border-radius:8px;font-size:17px;font-weight:bold}
button:active{background:#004d27}
label{font-weight:bold;color:#333;font-size:14px}
table{width:100%;border-collapse:collapse;background:white}
th{background:#006233;color:white;padding:10px;text-align:left}
td{padding:10px;border-bottom:1px solid #eee}
.badge{display:inline-block;background:#FFF3CD;color:#856404;padding:8px 12px;border-radius:20px;font-weight:bold}
.center{text-align:center}
a{color:#006233;font-weight:bold}
</style>
"""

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
        return STYLE + "<div class='card center'><h3>❌ Wrong login!</h3><a href='/'>Try Again</a></div>"
    return STYLE + """
    <div class='header'><h1>🏦 BUNNA BANK</h1><p>JIMMA DISTRICT • Daily Performance App</p></div>
    <div class='card'>
    <h2 class='center'>Welcome 👋</h2>
    <form method='post'>
    <label>Username</label><input name='user' placeholder='e.g. agaro or director'>
    <label>Password</label><input name='pw' type='password' placeholder='Password'>
    <button>LOGIN →</button>
    </form>
    <p class='center' style='color:#666;font-size:13px'>Manager: branch name / 1234<br>Director: director / jimma123</p>
    </div>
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
        return STYLE + f"<div class='header'><h1>✅ Saved!</h1></div><div class='card center'><h2>{branch}</h2><p>{today}<br>Your performance is sent to Director.</p><a href='/report'>Edit Again</a> | <a href='/logout'>Logout</a></div>"
    con=db(); rows=con.execute("SELECT kpi,value FROM reports WHERE branch=? AND date=?", (branch,today)).fetchall(); con.close()
    d=dict(rows)
    inputs="".join([f"<label>{k}</label><input name='{k}' type='number' step='any' value='{d.get(k,0)}'>" for k in KPIS])
    return STYLE + f"<div class='header'><h1>🏦 {branch} BRANCH</h1><p>Daily Report • {today}</p></div><div class='card'><form method='post'>{inputs}<br><button>SAVE TODAY'S PERFORMANCE ✅</button></form><p class='center'><a href='/logout'>Logout</a></p></div>"

@app.route("/director")
def director():
    if session.get("user")!="DIRECTOR": return redirect("/")
    today=str(date.today()); con=db()
    totals=con.execute("SELECT kpi, SUM(value) FROM reports WHERE date=? GROUP BY kpi", (today,)).fetchall()
    allrows=con.execute("SELECT branch,kpi,value FROM reports WHERE date=? ORDER BY branch", (today,)).fetchall()
    con.close()
    branches_reported=sorted(set([r[0] for r in allrows]))
    missing=[b for b in BRANCHES if b not in branches_reported]
    html = STYLE + f"<div class='header'><h1>📊 JIMMA DISTRICT TOTAL</h1><p>{today}</p></div><div class='card'><span class='badge'>Reported: {len(branches_reported)}/23</span><p><b>Missing:</b> {', '.join(missing) if missing else 'None - All Reported ✅'}</p></div><div class='card'><h3>District Totals</h3><table><tr><th>KPI</th><th>Total</th></tr>"
    for k,v in totals: html+=f"<tr><td>{k}</td><td><b>{v:,.0f}</b></td></tr>"
    html+="</table></div><div class='card'><h3>Branch Details</h3><table><tr><th>Branch</th><th>KPI</th><th>Value</th></tr>"
    for b,k,v in allrows: html+=f"<tr><td>{b}</td><td>{k}</td><td>{v:,.0f}</td></tr>"
    html+="</table><p class='center'><a href='/logout'>Logout</a></p></div>"
    return html

@app.route("/logout")
def logout():
    session.clear(); return redirect("/")

if __name__=="__main__":
    app.run(host="0.0.0.0", port=10000)