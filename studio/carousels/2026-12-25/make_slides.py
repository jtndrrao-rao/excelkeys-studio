import pathlib, sys, json
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
OUT = pathlib.Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
FD = HERE / "node_modules/@fontsource/noto-sans-devanagari/files"

faces = "".join(
    f"@font-face{{font-family:'NSD';font-weight:{w};src:url('{(FD / f'noto-sans-devanagari-devanagari-{w}-normal.woff2').as_uri()}') format('woff2');unicode-range:U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF;}}"
    for w in (500, 700, 800)
)

CSS = faces + """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;overflow:hidden;font-family:'Inter','NSD','Noto Color Emoji',sans-serif;color:#fff;
 background:radial-gradient(900px 600px at 85% -5%,rgba(124,58,237,.55),transparent 60%),radial-gradient(800px 600px at -10% 105%,rgba(37,99,235,.5),transparent 60%),linear-gradient(160deg,#0b1040 0%,#141a5c 55%,#1e1b6b 100%);position:relative}
.brand{position:absolute;top:44px;left:56px;display:flex;align-items:center;gap:14px;font-weight:800;font-size:30px;letter-spacing:4px}
.logo{width:56px;height:56px;background:#fff;border-radius:14px;display:flex;align-items:center;justify-content:center}
.num{position:absolute;top:50px;right:56px;font-weight:700;font-size:30px;color:#c7d2fe;background:rgba(255,255,255,.1);padding:8px 20px;border-radius:30px}
.wrap{position:absolute;top:130px;left:56px;right:56px;bottom:100px;display:flex;flex-direction:column;justify-content:center}
.tagline{display:inline-block;align-self:flex-start;background:#fcd34d;color:#0b1040;font-weight:800;font-size:34px;padding:8px 24px;border-radius:12px}
h1{font-weight:800;font-size:62px;line-height:1.18;margin-top:22px}
h1 b,.y{color:#fcd34d}
.c{color:#67e8f9}
.keys{display:flex;align-items:center;gap:14px;margin-top:26px;flex-wrap:wrap}
.k{background:#fff;color:#1e2a8a;font-weight:800;font-size:50px;padding:10px 28px;border-radius:16px;border-bottom:8px solid #a5b4fc;box-shadow:0 10px 24px rgba(0,0,0,.35);font-family:'Inter','NSD',sans-serif}
.p{font-weight:800;font-size:46px;color:#67e8f9}
.desc{font-size:39px;line-height:1.4;font-weight:500;margin-top:24px;color:#e0e7ff}
.card{background:#fff;color:#111827;border-radius:26px;padding:26px 30px;margin-top:26px;box-shadow:0 18px 40px rgba(0,0,0,.35)}
.card .lab{font-size:30px;font-weight:800;color:#4f46e5;letter-spacing:1px;margin-bottom:12px}
table{border-collapse:collapse;width:100%;font-size:39px}
td,th{border:2px solid #d1d5db;padding:10px 18px;text-align:left}
th{background:#eef2ff;color:#1e1b4b;font-weight:800}
td.n,th.n{text-align:right}
tr.hi td{background:#dcfce7;font-weight:700}
tr.dim td{color:#9ca3af}
.res{font-size:36px;font-weight:700;margin-top:14px;color:#065f46}
.fx{font-family:'Inter',monospace;font-size:36px;font-weight:700;background:#f3f4f6;border:2px solid #d1d5db;border-radius:10px;padding:8px 16px;display:inline-block;color:#1e3a8a}
.tip{margin-top:34px;background:rgba(252,211,77,.14);border:3px solid #fcd34d;border-radius:20px;padding:18px 24px;font-size:34px;line-height:1.35;font-weight:700;color:#fef3c7}
.swipe{position:absolute;bottom:34px;right:56px;font-size:30px;font-weight:700;color:#a5b4fc}
"""

KEY_SVG = """<svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="7.5" cy="15.5" r="4.5"/><path d="M10.7 12.3 20 3"/><path d="M16 7l3 3"/><path d="M18.5 4.5l2 2"/></svg>"""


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
{"<div class='swipe'>Swipe करो →</div>" if swipe else ""}
</body></html>"""


T = 8
slides = []

# 1 cover
slides.append(page(1, T, """
<div class='tagline' style='margin-top:40px'>MIS Executive की Daily List</div>
<h1 style='font-size:92px;margin-top:40px'>अभी भी सब कुछ<br><b>Mouse</b> से<br>करते हो? 😩</h1>
<div class='desc' style='font-size:46px;font-weight:700;color:#fff;margin-top:34px'>ये <span class='c'>6 Excel Shortcuts</span><br>रोज़ काम आएँगे 👇</div>
<div class='keys' style='margin-top:56px;gap:18px'>
<span class='k' style='font-size:40px'>Ctrl+Shift+L</span><span class='k' style='font-size:40px'>F4</span><span class='k' style='font-size:40px'>Ctrl+T</span>
<span class='k' style='font-size:40px'>Ctrl+;</span><span class='k' style='font-size:40px'>Alt H O I</span><span class='k' style='font-size:40px'>Ctrl+Shift+↓</span>
</div>
<div class='tip' style='text-align:center;margin-top:60px'>📌 Save करो, Report बनाते समय काम आएगा</div>
"""))

# 2 filter
slides.append(page(2, T, """
<div class='tagline'>#1 Filter एक झटके में</div>
""" + keys("Ctrl", "Shift", "L") + """
<div class='desc'>Header की किसी cell पर दबाओ: हर column पर <b class='y'>Filter ▼</b> लग जाएगा। दोबारा दबाओ तो हट जाएगा।</div>
<div class='card'><div class='lab'>EXAMPLE (dummy data)</div>
<table><tr><th>City ▼</th><th class='n'>Sales ▼</th></tr>
<tr class='dim'><td>Mumbai</td><td class='n'>120</td></tr>
<tr class='hi'><td>Pune</td><td class='n'>95</td></tr>
<tr class='dim'><td>Delhi</td><td class='n'>140</td></tr>
<tr class='hi'><td>Pune</td><td class='n'>80</td></tr></table>
<div class='res'>Pune चुना → सिर्फ 2 rows दिखीं: 95 + 80 = 175 ✓</div></div>
<div class='tip'>💡 हर Windows Excel (2007 से 365) में चलता है</div>
"""))

# 3 select to end
slides.append(page(3, T, """
<div class='tagline'>#2 आख़िरी Row तक Select</div>
""" + keys("Ctrl", "Shift", "↓") + """
<div class='desc'>A2 पर click करके दबाओ: नीचे की <b class='y'>आख़िरी भरी cell</b> तक पूरा column select, बिना scroll किए।</div>
<div class='card'><div class='lab'>EXAMPLE</div>
<table><tr><th>Cell</th><th>क्या हुआ</th></tr>
<tr><td>A2</td><td>यहाँ से शुरू</td></tr>
<tr class='hi'><td>A2:A501</td><td>500 rows select ✓</td></tr></table>
<div class='res'>नीचे Status Bar में दिखेगा: Count 500</div></div>
<div class='tip'>⚠ बीच में खाली cell हो तो selection वहीं रुक जाता है। फिर से दबाओ, आगे बढ़ेगा।</div>
"""))

# 4 F4
slides.append(page(4, T, """
<div class='tagline'>#3 Formula में $ Lock</div>
""" + keys("F4") + """
<div class='desc'>Formula लिखते समय <b class='y'>E1</b> पर cursor रखकर F4 दबाओ → <b class='y'>$E$1</b>. अब नीचे copy करने पर भी E1 नहीं खिसकेगा।</div>
<div class='card'><div class='lab'>EXAMPLE: Commission 5% (E1 में)</div>
<div class='fx'>C2: =B2*$E$1</div>
<table style='margin-top:14px'><tr><th class='n'>Sales (B)</th><th class='n'>Commission (C)</th></tr>
<tr><td class='n'>40,000</td><td class='n'>2,000</td></tr>
<tr><td class='n'>25,000</td><td class='n'>1,250</td></tr>
<tr><td class='n'>18,000</td><td class='n'>900</td></tr></table></div>
<div class='tip'>💡 F4 बार-बार दबाओ: $E$1 → E$1 → $E1 → E1</div>
"""))

# 5 date
slides.append(page(5, T, """
<div class='tagline'>#4 आज की Date, 1 सेकंड में</div>
""" + keys("Ctrl", ";") + """
<div class='desc'>Report पर आज की date डालो जो <b class='y'>कल भी नहीं बदलेगी</b>। =TODAY() हर दिन बदल जाता है।</div>
<div class='card'><div class='lab'>EXAMPLE: 25 Dec 2026 को</div>
<table><tr><th>तरीका</th><th>आज</th><th>कल खोलो तो</th></tr>
<tr class='hi'><td>Ctrl + ;</td><td>25-12-2026</td><td>25-12-2026</td></tr>
<tr><td>=TODAY()</td><td>25-12-2026</td><td>26-12-2026</td></tr></table>
<div class='res' style='color:#374151;font-weight:600;font-size:34px'>Date का format आपकी system setting जैसा दिखेगा</div></div>
<div class='tip'>⏰ Time चाहिए? <span class='k' style='font-size:34px;padding:4px 14px;border-bottom-width:5px'>Ctrl</span> + <span class='k' style='font-size:34px;padding:4px 14px;border-bottom-width:5px'>Shift</span> + <span class='k' style='font-size:34px;padding:4px 14px;border-bottom-width:5px'>;</span></div>
"""))

# 6 autofit
slides.append(page(6, T, """
<div class='tagline'>#5 ##### गायब, Column Fit</div>
""" + keys("Alt", "H", "O", "I", sep="→") + """
<div class='desc'>Columns select करो (<b class='y'>Ctrl + A</b>), फिर ये keys <b class='y'>एक-एक करके</b> दबाओ: हर column अपने data जितना चौड़ा।</div>
<div class='card'><div class='lab'>BEFORE → AFTER</div>
<table><tr><th>पहले</th><th>बाद में</th></tr>
<tr><td style='color:#b91c1c;font-weight:800'>########</td><td class='n' style='font-weight:700'>1,25,000</td></tr>
<tr><td style='color:#b91c1c;font-weight:800'>########</td><td class='n' style='font-weight:700'>25-12-2026</td></tr></table>
<div class='res'>Number और date पूरे दिखने लगे ✓</div></div>
<div class='tip'>💡 Keys साथ में नहीं दबानी: Alt छोड़ो, फिर H, फिर O, फिर I</div>
"""))

# 7 table
slides.append(page(7, T, """
<div class='tagline'>#6 Data को Table बनाओ</div>
""" + keys("Ctrl", "T") + """
<div class='desc'>Data में कहीं भी click करो, दबाओ, फिर OK: Filter, रंगीन rows और <b class='y'>अपने-आप बढ़ने वाली range</b>, सब एक साथ।</div>
<div class='card'><div class='lab'>EXAMPLE: Total = SUM(Table1[Sales])</div>
<table><tr><th>Month</th><th class='n'>Sales</th></tr>
<tr><td>Jan</td><td class='n'>120</td></tr><tr><td>Feb</td><td class='n'>135</td></tr><tr><td>Mar</td><td class='n'>150</td></tr>
<tr class='hi'><td>Apr (नई row)</td><td class='n'>160</td></tr></table>
<div class='res'>Total 405 था → Apr जोड़ते ही अपने-आप 565 ✓</div></div>
<div class='tip'>💡 Formula की range बदलनी नहीं पड़ती, Table खुद बढ़ती है</div>
"""))

# 8 CTA
slides.append(page(8, T, """
<div class='tagline'>आज के 6 Shortcuts</div>
<div class='card' style='padding:22px 30px'>
<table style='font-size:36px'>
<tr><td><b>Ctrl+Shift+L</b></td><td>Filter लगाओ/हटाओ</td></tr>
<tr><td><b>Ctrl+Shift+↓</b></td><td>आख़िरी row तक select</td></tr>
<tr><td><b>F4</b></td><td>$ Lock</td></tr>
<tr><td><b>Ctrl+;</b></td><td>आज की date</td></tr>
<tr><td><b>Alt H O I</b></td><td>Column fit</td></tr>
<tr><td><b>Ctrl+T</b></td><td>Table बनाओ</td></tr></table></div>
<h1 style='font-size:64px;text-align:center;margin-top:34px'>Save करो, <b>दोस्त को भेजो</b> 📌</h1>
<div class='desc' style='text-align:center;margin-top:12px'>उस दोस्त को जो अभी भी Mouse से Filter लगाता है 😄</div>
<div style='display:flex;justify-content:center;margin-top:30px'><span style='background:linear-gradient(90deg,#2563eb,#7c3aed);font-weight:800;font-size:44px;padding:16px 44px;border-radius:50px;box-shadow:0 12px 30px rgba(0,0,0,.35)'>+ Follow @excelkeys</span></div>
<div class='desc' style='text-align:center;font-weight:700;color:#67e8f9;margin-top:44px'>📥 Free Excel templates: excelkeys.in</div>
""", swipe=False))

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
    for i, h in enumerate(slides, 1):
        f = HERE / f"s{i}.html"
        f.write_text(h, encoding="utf-8")
        pg.goto(f.as_uri())
        pg.wait_for_timeout(400)
        # overflow check
        over = pg.evaluate("""()=>{const w=document.querySelector('.wrap');const r=w.getBoundingClientRect();let bad=[];
          for(const el of w.querySelectorAll('*')){const e=el.getBoundingClientRect();if(e.width&&(e.bottom>r.bottom+1||e.right>r.right+1))bad.push(el.className||el.tagName)};
          return {sh:w.scrollHeight,ch:w.clientHeight,bad:bad.slice(0,5)}}""")
        print(i, over)
        pg.screenshot(path=str(OUT / f"slide-{i:02d}.png"))
    b.close()
