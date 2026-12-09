import sqlite3
from flask import Flask, request, redirect, session
from datetime import date

app = Flask(__name__)
app.secret_key = "bunna-jimma-v2"

BRANCHES = ["JIMMA","GAMBELLA","NEKEMTE","ASSOSA","GHIMBI","ANGER GUTEE","BONGA","NEJO","NEWLAND","ABAJIFAR","MIZAN TEFERI","TEPPI","METU","BEDELLE","AGARO","METTI","AMAN","HERMATA","Limmu","ABAMEGAL","GESHA","CHORA","DIMA"]
KPIS = ["Deposit (Birr)","Customer (No)","Mobile Banking (No)","Merchants (No)","DFS Disbursement (Birr)","DFS Collection (Birr)","FCY (USD)"]
LOGO = "https://bunnabanksc.com/wp-content/uploads/2023/06/logo-1-768x268.png"

STYLE = """
<style>
body{font-family:Arial;background:#7A1A1A;margin:0}
.header{background:white;padding:15px;text-align:center;border-bottom:6px solid #C9A227}
.header img{max-width:260px;width:90%}
.header p{color:#7A1A1A;font-weight:bold;margin:5px}
.card{background:white;max-width:650px;margin:15px auto;padding:20px;border-radius:14px;border:3px solid #C9A227}
input,select,textarea{width:100%;padding:13px;margin:7px 0;border:2px solid #7A1A1A;border-radius:10px;font-size:15px;box-sizing:border-box}
button{width:100%;padding:14px;background:#7A1A1A;color:white;border:none;border-radius:10px;font-size:17px;font-weight:bold}
.btn-gold{display:block;text-align:center;padding:13px;background:#C9A227;color:#7A1A1A;border-radius:10px;font-weight:bold;text-decoration:none;margin:8px 0}
table{width:100%;border-collapse:collapse} th{background:#7A1A1A;color:#FFD700;padding:10px;text-align:left} td{padding:10px;border-bottom:1px solid #eee}
.badge{background:#7A1A1A;color:#FFD700;padding:6px 12px;border-radius:20px;font-weight:bold}
.good{color:green;font-weight:bold} .weak{color:red;font-weight:bold}
h2,h3{color:#7A1A1A} .center{text-align:center} a{color:#7A1A1A;font-weight:bold}
</style>
"""
def db():
    c=sqlite3.connect("bunna_v2.db")
    c.execute("CREATE TABLE IF NOT EXISTS staff_reports(id INTEGER PRIMARY KEY, date TEXT, branch TEXT, staff TEXT, kpi TEXT, target REAL, actual REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS directions(id INTEGER PRIMARY KEY, date TEXT, msg TEXT)")
    return c
def hdr(s): return f"<div class='header'><img src='{LOGO}'><p>{s}</p></div>"

@app.route("/", methods=["GET","POST"])
def login():
    if request.method=="POST":
        u=request.form["user"].strip().lower(); p=request.form["pw"].strip()
        if u=="director" and p=="jimma123": session["user"]="DIRECTOR"; return redirect("/director")
        if p=="1234" and u:
            # Staff login: username = staff name, branch chosen on next page
            session["user"]=u.upper(); return redirect("/staff")
        return STYLE+"<div class='card center'><h3>Wrong login</h3><a href='/'>Try Again</a></div>"
    return STYLE+hdr("JIMMA DISTRICT • Staff Daily Activity • Bank of the Visionaries!")+"""
    <div class='card'><h2 class='center'>Welcome 👋</h2><form method='post'>
    <label>Your Name (Staff)</label><input name='user' placeholder='e.g. abebe'>
    <label>Password</label><input name='pw' type='password' placeholder='1234 for staff'>
    <button>LOGIN →</button></form>
    <p class='center' style='font-size:13px;color:#666'>Staff: your name / 1234<br>Director: director / jimma123<br>Branch Manager: your name / 1234 - select your branch inside</p></div>"""

@app.route("/staff", methods=["GET","POST"])
def staff():
    if "user" not in session or session.get("user")=="DIRECTOR": return redirect("/")
    staff=session["user"]; today=str(date.today())
    if request.method=="POST":
        branch=request.form["branch"]; con=db()
        for k in KPIS:
            t=request.form.get("T_"+k,0) or 0; a=request.form.get("A_"+k,0) or 0
            con.execute("DELETE FROM staff_reports WHERE date=? AND staff=? AND kpi=?", (today,staff,k))
            con.execute("INSERT INTO staff_reports(date,branch,staff,kpi,target,actual) VALUES(?,?,?,?,?,?)", (today,branch,staff,k,float(t),float(a)))
        con.commit(); con.close()
        return STYLE+hdr("✅ Saved!")+f"<div class='card center'><h2>Thank you {staff}</h2><p>Your activity is sent to Branch Manager & Director.<br>Good luck! 🏆</p><a href='/staff'>Edit Again</a> | <a href='/logout'>Logout</a></div>"
    con=db(); rows=con.execute("SELECT kpi,target,actual FROM staff_reports WHERE date=? AND staff=?", (today,staff)).fetchall(); dirs=con.execute("SELECT msg FROM directions ORDER BY id DESC LIMIT 3").fetchall(); con.close()
    d={r[0]:(r[1],r[2]) for r in rows}
    opts="".join([f"<option>{b}</option>" for b in BRANCHES])
    inputs=""
    for k in KPIS:
        t,a=d.get(k,(0,0)); inputs+=f"<label>{k}</label><div style='display:flex;gap:8px'><input name='T_{k}' type='number' placeholder='Target / Budget' value='{t}'><input name='A_{k}' type='number' placeholder='Accomplishment' value='{a}'></div>"
    dir_html="<br>".join([f"📢 {x[0]}" for x in dirs]) if dirs else "No direction today"
    return STYLE+hdr(f"Staff: {staff} • {today} • Target vs Accomplishment")+f"<div class='card'><h3>📢 Director Direction</h3><p>{dir_html}</p></div><div class='card'><form method='post'><label>Select Your Branch</label><select name='branch'>{opts}</select>{inputs}<br><button>SAVE MY DAILY ACTIVITY ✅</button></form><p class='center'><a href='/logout'>Logout</a></p></div>"

@app.route("/director", methods=["GET","POST"])
def director():
    if session.get("user")!="DIRECTOR": return redirect("/")
    today=str(date.today()); con=db()
    if request.method=="POST":
        msg=request.form["msg"]; con.execute("INSERT INTO directions(date,msg) VALUES(?,?)", (today,msg)); con.commit()
    rows=con.execute("SELECT branch,staff,kpi,target,actual FROM staff_reports WHERE date=?", (today,)).fetchall()
    dirs=con.execute("SELECT msg FROM directions ORDER BY id DESC LIMIT 3").fetchall(); con.close()
    # Staff total performance
    from collections import defaultdict
    staff_tot=defaultdict(lambda:[0,0]); branch_tot=defaultdict(lambda:[0,0])
    for b,s,k,t,a in rows:
        staff_tot[(b,s)][0]+=t; staff_tot[(b,s)][1]+=a; branch_tot[b][0]+=t; branch_tot[b][1]+=a
    ranked=sorted(staff_tot.items(), key=lambda x: (x[1][1]/x[1][0]*100 if x[1][0] else 0), reverse=True)
    html=STYLE+hdr(f"DIRECTOR DASHBOARD • {today}")+f"<div class='card'><h3>📢 Send Direction to All Staff</h3><form method='post'><textarea name='msg' placeholder='e.g. Good job Agaro! All branches must focus on Deposit today...'></textarea><button>SEND DIRECTION 📢</button></form><p>{'<br>'.join(['📢 '+x[0] for x in dirs])}</p></div>"
    html+="<div class='card'><h3>🏆 TOP STAFF - FOR RECOGNITION</h3><table><tr><th>Staff</th><th>Branch</th><th>Target</th><th>Actual</th><th>%</th></tr>"
    for (b,s),(t,a) in ranked[:5]:
        pct=round(a/t*100,1) if t else 0; html+=f"<tr><td>🏆 {s}</td><td>{b}</td><td>{t:,.0f}</td><td>{a:,.0f}</td><td class='good'>{pct}%</td></tr>"
    html+="</table></div><div class='card'><h3>⚠️ WEAK LIST - NEED SUPPORT / DIRECTION</h3><table><tr><th>Staff</th><th>Branch</th><th>Target</th><th>Actual</th><th>%</th></tr>"
    for (b,s),(t,a) in ranked:
        pct=round(a/t*100,1) if t else 0
        if pct<50: html+=f"<tr><td>{s}</td><td>{b}</td><td>{t:,.0f}</td><td>{a:,.0f}</td><td class='weak'>{pct}%</td></tr>"
    html+="</table></div><div class='card'><h3>📊 Branch Totals - Target vs Actual</h3><table><tr><th>Branch</th><th>Target</th><th>Actual</th><th>%</th></tr>"
    for b,(t,a) in sorted(branch_tot.items()):
        pct=round(a/t*100,1) if t else 0; html+=f"<tr><td>{b}</td><td>{t:,.0f}</td><td>{a:,.0f}</td><td>{pct}%</td></tr>"
    html+="</table></div><div class='card'><h3>📋 All Staff Details</h3><table><tr><th>Staff</th><th>Branch</th><th>KPI</th><th>Target</th><th>Actual</th><th>%</th></tr>"
    for b,s,k,t,a in rows:
        pct=round(a/t*100,1) if t else 0; html+=f"<tr><td>{s}</td><td>{b}</td><td>{k}</td><td>{t:,.0f}</td><td>{a:,.0f}</td><td>{pct}%</td></tr>"
    html+="</table><p class='center'><a href='/logout'>Logout</a></p></div>"
    return html

@app.route("/logout")
def logout(): session.clear(); return redirect("/")
if __name__=="__main__": app.run(host="0.0.0.0", port=10000)