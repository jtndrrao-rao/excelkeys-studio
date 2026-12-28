# Carousel 2026-12-29: 5 date formulas for HR (English only, Founder rule 27 Dec 2026)
# Every number below was recalculated in LibreOffice before rendering.
import pathlib, sys
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
OUT.mkdir(parents=True, exist_ok=True)

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;overflow:hidden;font-family:'Inter','DejaVu Sans',sans-serif;color:#fff;
 background:radial-gradient(900px 600px at 85% -5%,rgba(124,58,237,.55),transparent 60%),radial-gradient(800px 600px at -10% 105%,rgba(37,99,235,.5),transparent 60%),linear-gradient(160deg,#0b1040 0%,#141a5c 55%,#1e1b6b 100%);position:relative}
.brand{position:absolute;top:44px;left:56px;display:flex;align-items:center;gap:14px;font-weight:800;font-size:30px;letter-spacing:4px}
.logo{width:56px;height:56px;background:#fff;border-radius:14px;display:flex;align-items:center;justify-content:center}
.num{position:absolute;top:50px;right:56px;font-weight:700;font-size:30px;color:#c7d2fe;background:rgba(255,255,255,.1);padding:8px 20px;border-radius:30px}
.wrap{position:absolute;top:130px;left:56px;right:56px;bottom:100px;display:flex;flex-direction:column;justify-content:center}
.tagline{display:inline-block;align-self:flex-start;background:#fcd34d;color:#0b1040;font-weight:800;font-size:34px;padding:8px 24px;border-radius:12px}
h1{font-weight:800;font-size:62px;line-height:1.15;margin-top:22px}
h1 b,.y{color:#fcd34d}
.c{color:#67e8f9}
.fxbig{margin-top:24px;background:#fff;color:#1e2a8a;font-weight:800;font-size:46px;padding:16px 26px;border-radius:18px;border-bottom:8px solid #a5b4fc;box-shadow:0 10px 24px rgba(0,0,0,.35);align-self:flex-start}
.fxbig .r{color:#2563eb}.fxbig .g{color:#059669}.fxbig .o{color:#c2410c}
.keys{display:flex;align-items:center;gap:14px;margin-top:26px;flex-wrap:wrap}
.k{background:#fff;color:#1e2a8a;font-weight:800;font-size:50px;padding:10px 28px;border-radius:16px;border-bottom:8px solid #a5b4fc;box-shadow:0 10px 24px rgba(0,0,0,.35)}
.p{font-weight:800;font-size:46px;color:#67e8f9}
.desc{font-size:38px;line-height:1.38;font-weight:500;margin-top:22px;color:#e0e7ff}
.card{background:#fff;color:#111827;border-radius:26px;padding:24px 30px;margin-top:24px;box-shadow:0 18px 40px rgba(0,0,0,.35)}
.card .lab{font-size:30px;font-weight:800;color:#4f46e5;letter-spacing:1px;margin-bottom:12px}
table{border-collapse:collapse;width:100%;font-size:36px}
td,th{border:2px solid #d1d5db;padding:10px 16px;text-align:left}
th{background:#eef2ff;color:#1e1b4b;font-weight:800}
td.n,th.n{text-align:right}
tr.hi td{background:#dcfce7;font-weight:700}
.res{font-size:36px;font-weight:700;margin-top:14px;color:#065f46}
.tip{margin-top:30px;background:rgba(252,211,77,.14);border:3px solid #fcd34d;border-radius:20px;padding:18px 24px;font-size:34px;line-height:1.35;font-weight:700;color:#fef3c7}
.chips{display:flex;flex-wrap:wrap;gap:16px;margin-top:44px}
.chip{background:#fff;color:#1e2a8a;font-weight:800;font-size:38px;padding:10px 22px;border-radius:14px;border-bottom:6px solid #a5b4fc}
.swipe{position:absolute;bottom:34px;right:56px;font-size:30px;font-weight:700;color:#a5b4fc}
"""

KEY_SVG = """<svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="7.5" cy="15.5" r="4.5"/><path d="M10.7 12.3 20 3"/><path d="M16 7l3 3"/><path d="M18.5 4.5l2 2"/></svg>"""
OK = "<span style='color:#059669'>&#10004;</span>"


def keys(*ks, sep="+"):
    out = []
    for i, k in enumerate(ks):
        if i:
            out.append(f"<span class='p'>{sep}</span>")
        out.append(f"<span class='k'>{k}</span>")
    return "<div class='keys'>" + "".join(out) + "</div>"


def page(n, total, body, swipe=True):
    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>
<div class='brand'><div class='logo'>{KEY_SVG}</div>EXCEL KEYS</div>
<div class='num'>{n}/{total}</div>
<div class='wrap'>{body}</div>
{"<div class='swipe'>Swipe &rarr;</div>" if swipe else ""}
</body></html>"""


T = 8
S = []

S.append(page(1, T, """
<div class='tagline' style='margin-top:30px'>For HR &amp; Payroll teams</div>
<h1 style='font-size:96px;margin-top:40px'>Still counting<br>tenure on a<br><b>calendar?</b></h1>
<div class='desc' style='font-size:48px;font-weight:700;color:#fff;margin-top:36px'><span class='c'>5 Excel date formulas</span><br>that do it in 1 second</div>
<div class='chips'><span class='chip'>DATEDIF</span><span class='chip'>EDATE</span><span class='chip'>EOMONTH</span><span class='chip'>NETWORKDAYS</span></div>
<div class='tip' style='text-align:center;margin-top:56px'>Save this for your next payroll run</div>
"""))

S.append(page(2, T, """
<div class='tagline'>#1 Tenure in years + months</div>
<div class='fxbig'>=DATEDIF(<span class='r'>B2</span>,<span class='g'>C2</span>,"Y")</div>
<div class='fxbig' style='margin-top:16px'>=DATEDIF(<span class='r'>B2</span>,<span class='g'>C2</span>,"YM")</div>
<div class='desc'><b class='y'>"Y"</b> = full years. <b class='y'>"YM"</b> = extra months after that.</div>
<div class='card'><div class='lab'>EXAMPLE (dummy data)</div>
<table><tr><th>Joined (B2)</th><th>As on (C2)</th><th class='n'>Y</th><th class='n'>YM</th></tr>
<tr class='hi'><td>15-Mar-2021</td><td>31-Dec-2026</td><td class='n'>5</td><td class='n'>9</td></tr></table>
<div class='res'>Tenure = 5 years 9 months """ + OK + """</div></div>
<div class='tip'>DATEDIF does not show in the formula list. Type it in full: it still works.</div>
"""))

S.append(page(3, T, """
<div class='tagline'>#2 Probation end date</div>
<div class='fxbig'>=EDATE(<span class='r'>B2</span>,<span class='o'>6</span>)</div>
<div class='desc'>Adds <b class='y'>6 months</b> to the joining date. Change 6 to 3 for a 3-month probation.</div>
<div class='card'><div class='lab'>EXAMPLE (dummy data)</div>
<table><tr><th>Joined (B2)</th><th>Probation ends</th></tr>
<tr class='hi'><td>10-Aug-2026</td><td>10-Feb-2027</td></tr>
<tr class='hi'><td>31-Aug-2026</td><td>28-Feb-2027</td></tr></table>
<div class='res'>Month lengths handled for you """ + OK + """</div></div>
<div class='tip'>31 Aug + 6 months = 28 Feb, because February 2027 has only 28 days.</div>
"""))

S.append(page(4, T, """
<div class='tagline'>#3 Days to pay in joining month</div>
<div class='fxbig' style='font-size:44px'>=EOMONTH(<span class='r'>B2</span>,0)-<span class='r'>B2</span>+1</div>
<div class='desc'><b class='y'>EOMONTH(B2,0)</b> = last day of the joining month. Subtract the joining date, then add 1.</div>
<div class='card'><div class='lab'>EXAMPLE (dummy data)</div>
<table><tr><th>Step</th><th class='n'>Value</th></tr>
<tr><td>Joined (B2)</td><td class='n'>10-Aug-2026</td></tr>
<tr><td>EOMONTH(B2,0)</td><td class='n'>31-Aug-2026</td></tr>
<tr class='hi'><td>31 &minus; 10 + 1</td><td class='n'>22 days</td></tr></table></div>
<div class='tip'>+1 counts the joining day too. Result looks like a date? Press Ctrl+Shift+~ to see 22.</div>
"""))

S.append(page(5, T, """
<div class='tagline'>#4 Working days in a month</div>
<div class='fxbig' style='font-size:42px'>=NETWORKDAYS(<span class='r'>B2</span>,<span class='g'>C2</span>,<span class='o'>H2</span>)</div>
<div class='desc'>Start, end and your <b class='y'>holiday list</b> (H2). Saturday and Sunday are skipped.</div>
<div class='card'><div class='lab'>DEC 2026: 1-Dec to 31-Dec, holiday 25-Dec</div>
<table><tr><th>Week</th><th>Formula</th><th class='n'>Days</th></tr>
<tr class='hi'><td>Mon&ndash;Fri</td><td>NETWORKDAYS</td><td class='n'>22</td></tr>
<tr class='hi'><td>Mon&ndash;Sat</td><td>NETWORKDAYS.INTL<br>(B2,C2,<b>11</b>,H2)</td><td class='n'>26</td></tr></table></div>
<div class='tip'>Weekend code 11 = only Sunday off. NETWORKDAYS.INTL needs Excel 2010 or later.</div>
"""))

S.append(page(6, T, """
<div class='tagline'>#5 Retirement date at 60</div>
<div class='fxbig'>=EOMONTH(<span class='r'>B2</span>,<span class='o'>720</span>)</div>
<div class='desc'><b class='y'>720 months = 60 years.</b> EOMONTH gives the last day of the month of the 60th birthday.</div>
<div class='card'><div class='lab'>EXAMPLE (dummy data)</div>
<table><tr><th>Formula</th><th class='n'>Result</th></tr>
<tr><td>Date of birth (B2)</td><td class='n'>18-Jul-1970</td></tr>
<tr><td>=EDATE(B2,720)</td><td class='n'>18-Jul-2030</td></tr>
<tr class='hi'><td>=EOMONTH(B2,720)</td><td class='n'>31-Jul-2030</td></tr></table></div>
<div class='tip'>Retirement rules differ by company. Check your HR policy before you use it.</div>
"""))

S.append(page(7, T, """
<div class='tagline'>Common mistake</div>
<h1 style='font-size:72px'>Formula shows<br><b>46428?</b></h1>
<div class='desc'>Nothing is wrong. Excel stores every date as a number. Just give the cell a date format:</div>
""" + keys("Ctrl", "Shift", "#") + """
<div class='card'><div class='lab'>BEFORE &rarr; AFTER</div>
<table><tr><th>=EDATE(B2,6)</th><th>After Ctrl+Shift+#</th></tr>
<tr class='hi'><td style='color:#b91c1c;font-weight:800'>46428</td><td>10-Feb-27</td></tr></table></div>
<div class='tip'># is on the 3 key, so you press Ctrl+Shift+3. For <span style='white-space:nowrap'>10-02-2027</span>, use Ctrl+1 &rarr; Date.</div>
"""))

S.append(page(8, T, """
<div class='tagline'>Your HR date cheat sheet</div>
<div class='card' style='padding:20px 28px'>
<table style='font-size:34px'>
<tr><td><b>DATEDIF(B2,C2,"Y")</b></td><td>Tenure</td></tr>
<tr><td><b>EDATE(B2,6)</b></td><td>Probation end</td></tr>
<tr><td><b>EOMONTH(B2,0)-B2+1</b></td><td>Pay days, joining month</td></tr>
<tr><td><b>NETWORKDAYS</b></td><td>Working days</td></tr>
<tr><td><b>EOMONTH(B2,720)</b></td><td>Retirement at 60</td></tr></table></div>
<h1 style='font-size:58px;text-align:center;margin-top:30px'>Save this.<br><b>Send it to your HR friend.</b></h1>
<div class='desc' style='text-align:center;margin-top:10px'>The one who still counts tenure on a calendar.</div>
<div style='display:flex;justify-content:center;margin-top:28px'><span style='background:linear-gradient(90deg,#2563eb,#7c3aed);font-weight:800;font-size:44px;padding:16px 44px;border-radius:50px;box-shadow:0 12px 30px rgba(0,0,0,.35)'>+ Follow @excelkeys</span></div>
<div class='desc' style='text-align:center;font-weight:700;color:#67e8f9;margin-top:36px'>Free Excel templates: excelkeys.in</div>
""", swipe=False))

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
    for i, h in enumerate(S, 1):
        pg.set_content(h)
        pg.wait_for_timeout(300)
        over = pg.evaluate("""()=>{const w=document.querySelector('.wrap');const r=w.getBoundingClientRect();let bad=[];
          for(const el of w.querySelectorAll('*')){const e=el.getBoundingClientRect();if(e.width&&(e.bottom>r.bottom+1||e.right>r.right+1||e.top<r.top-1))bad.push(el.className||el.tagName)};
          return {sh:w.scrollHeight,ch:w.clientHeight,bad:bad.slice(0,5)}}""")
        print(i, over)
        pg.screenshot(path=str(OUT / f"slide-{i:02d}.png"))
    b.close()
