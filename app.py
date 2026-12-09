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

LOGO = "https://bunnabanksc.com/wp-content/uploads/2023/06/logo-1-768x268.png"

STYLE = """
<style>
body{font-family:Arial,sans-serif;background:#7A1A1A;margin:0;padding:0}
.header{background:white;padding:18px 12px;text-align:center;border-bottom:6px solid #C9A227}
.header img{max-width:280px;width:90%}
.header p{margin:6px 0 0;color:#7A1A1A;font-weight:bold;font-size:14px}
.card{background:white;max-width:540px;margin:18px auto;padding:22px;border-radius:16px;border:3px solid #C9A227;box-shadow:0 6px 16px rgba(0,0,0,0.3)}
input{width:100%;padding:14px;margin:8px 0;border:2px solid #7A1A1A;border-radius:10px;font-size:16px;box-sizing:border-box;background:#FFF8F0}
button{width:100%;padding:15px;background:#7A1A1A;color:white;border:none;border-radius:10px;font-size:18px;font-weight:bold}
button:active{background:#5A1212}
label{font-weight:bold;color:#7A1A1A;font-size:14px}
table{width:100%;border-collapse:collapse;background:white}
th{background:#7A1A1A;color:#FFD700;padding:11px;text-align:left}
td{padding:11px;border-bottom:1px solid #F0D9A0;color:#222}
.badge{display:inline-block;background:#7A1A1A;color:#FFD700;padding:9px 14px;border-radius:20px;font-weight:bold}
.center{text-align:center}
a{color:#7A1A1A;font-weight:bold}
h2,h3{color:#7A1A1A}
.footer{text-align:center;color:white;font-size:12px;padding:10px}
</style>
"""

def db():
    con = sqlite3.connect("bunna_jimma.db")
    con.execute("CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY, branch TEXT, date TEXT, kpi TEXT, value REAL)")
    return con

def header(sub):
    return f"<div class='header'><img src='{LOGO}'><p>{sub}</p></div>"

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
    return STYLE + header("JIMMA DISTRICT • Daily Performance App • Bank of the Visionaries!") + """
    <div class='card'>
    <h2 class='center'>Welcome 👋</h2>
    <form method='post'>
    <label>Username</label><input name='user' placeholder='e.g. agaro or director'>
    <label>Password</label><input name='pw' type='password' placeholder='Password'>
    <button>LOGIN →</button>
    </form>
    <p class='center' style='color:#666;font-size:13px'>Manager: branch name / 1234<br>Director: director / jimma123</p>
    </div>
    <div class='footer'>BUNNA BANK S.C. • www.bunnabanksc.com • Contact Center 8501</div>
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
        return STYLE + header("✅ Saved!") + f"<div class='card center'><h2>{branch}</h2><p>{today}<br>Your performance is sent to Director.</p><a href='/report'>Edit Again</a> | <a href='/logout'>Logout</a></div>"
    con=db(); rows=con.execute("SELECT kpi,value FROM reports WHERE branch=? AND date=?", (branch,today)).fetchall(); con.close()
    d=dict(rows)
    inputs="".join([f"<label>{k}</label><input name='{k}' type='number' step='any' value='{d.get(k,0)}'>" for k in KPIS])
    return STYLE + header(f"{branch} BRANCH • Daily Report • {today}") + f"<div class='card'><form method='post'>{inputs}<br><button>SAVE TODAY'S PERFORMANCE ✅</button></form><p class='center'><a href='/logout'>Logout</a></p></div>"

@app.route("/director")
def director():
    if session.get("user")!="DIRECTOR": return redirect("/")
    today=str(date.today()); con=db()
    totals=con.execute("SELECT kpi, SUM(value) FROM reports WHERE date=? GROUP BY kpi", (today,)).fetchall()
    allrows=con.execute("SELECT branch,kpi,value FROM reports WHERE date=? ORDER BY branch", (today,)).fetchall()
    con.close()
    branches_reported=sorted(set([r[0] for r in allrows]))
    missing=[b for b in BRANCHES if b not in branches_reported]
    html = STYLE + header(f"JIMMA DISTRICT TOTAL • {today}") + f"<div class='card'><span class='badge'>Reported: {len(branches_reported)}/23</span><p><b>Missing:</b> {', '.join(missing) if missing else 'None - All Reported ✅'}</p></div><div class='card'><h3>District Totals</h3><table><tr><th>KPI</th><th>Total</th></tr>"
    for k,v in totals: html+=f"<tr><td>{k}</td><td><b>{v:,.0f}</b></td></tr>"
    html+="</table></div><div class='card'><h3>Branch Details</h3><table><tr><th>Branch</th><th>KPI</th><th>Value</th></tr>"
    for b,k,v in allrows: html+=f"<tr><td>{b}</td><td>{k}</td><td>{v:,.0f}</td></tr>"
    html+="</table><p class='center'><a href='/logout'>Logout</a></p></div><div class='footer'>BUNNA BANK S.C. • www.bunnabanksc.com</div>"
    return html

@app.route("/logout")
def logout():
    session.clear(); return redirect("/")

if __name__=="__main__":
    app.run(host="0.0.0.0", port=10000)