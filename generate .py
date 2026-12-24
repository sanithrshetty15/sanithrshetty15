import os, json, datetime as dt, urllib.request
from html import escape
from PIL import Image, ImageOps, ImageFilter

USER = "sanithrshetty15"
THEMES = {"dark": dict(bg="#0d1117", fg="#e6edf3", dim="#8b949e", off="#21262d", a="#ff3b3b"),
          "light": dict(bg="#ffffff", fg="#1f2328", dim="#656d76", off="#ebedf0", a="#d1242f")}
FONT = {"S":"01111 10000 10000 01110 00001 00001 11110", "A":"01110 10001 10001 11111 10001 10001 10001",
        "N":"10001 11001 11001 10101 10011 10011 10001", "I":"11111 00100 00100 00100 00100 00100 11111",
        "T":"11111 00100 00100 00100 00100 00100 00100", "H":"10001 10001 10001 11111 10001 10001 10001"}

def sq(x, y, s, fill, op=1, delay=None):
    anim = f' class="p" style="animation-delay:{delay:.2f}s"' if delay is not None else ""
    return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="1" fill="{fill}" fill-opacity="{op:.2f}"{anim}/>'

def text(x, y, s, fill, size=14, bold=False):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{700 if bold else 400}">{escape(s)}</text>'

def head(c, title, cmd):
    return sq(20, 20, 11, c["a"]) + text(40, 30, title, c["fg"], 16, True) + text(50 + len(title)*10, 30, cmd, c["dim"], 13)

def fetch():
    token = os.getenv("GH_TOKEN")
    if not token:
        return None
    q = """query($u:String!){user(login:$u){followers{totalCount}
    repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount
      nodes{stargazerCount languages(first:10){edges{size node{name}}}}}
    contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": USER}}).encode(),
                                 {"Authorization": f"Bearer {token}"})
    return json.load(urllib.request.urlopen(req))["data"]["user"]

def portrait(c, dark):
    for f in ("photo.jpg", "photo.png"):
        if os.path.exists(f):
            img = ImageOps.fit(ImageOps.exif_transpose(Image.open(f)).convert("RGBA"), (48, 48), Image.LANCZOS)
            gray = ImageOps.autocontrast(img.convert("L"), cutoff=1, mask=img.getchannel("A"))
            gray = Image.blend(gray, ImageOps.equalize(img.convert("L"), mask=img.getchannel("A").point(lambda a: 255 if a > 127 else 0)), .6)
            gray = gray.filter(ImageFilter.UnsharpMask(1, 120, 0))
            out = ""
            for y in range(48):
                for x in range(48):
                    if img.getpixel((x, y))[3] > 127:
                        v = gray.getpixel((x, y)) / 255
                        v = .08 + .92 * (v if dark else 1 - v)
                        out += sq(30 + x*5, 25 + y*5, 4, c["a"], v, (x + y) * .02)
            return out
    return "".join(sq(30 + x*24, 25 + y*24, 21, c["a"], .15 + ((x*7 + y*3) % 8)/10, (x+y)*.08) for x in range(10) for y in range(10))

def hero(c, dark):
    out = portrait(c, dark)
    for i, ch in enumerate("SANITH"):
        for y, row in enumerate(FONT[ch].split()):
            for x, bit in enumerate(row):
                if bit == "1":
                    out += sq(300 + i*84 + x*14, 75 + y*14, 12, c["a"], 1, (i*5 + x) * .04)
    out += text(300, 215, "Sanith R Shetty · aspiring full stack developer", c["fg"], 16)
    return 290, out + text(300, 242, "I turn curiosity and crazy ideas into working projects", c["dim"])

def about(c):
    log = [("HEAD -> main", "building LastMile Carbon, a carbon-aware delivery platform"),
           ("learning", "backend development, APIs and database design"),
           ("practice", "DSA and problem solving"),
           ("project", "AquaBuddy, an e-waste water extraction robot prototype"),
           ("open", "to open-source collaboration")]
    out = head(c, "about", "git log --graph") + f'<path d="M30 62V{62+28*4}" stroke="{c["a"]}" stroke-width="2"/>'
    for i, (tag, msg) in enumerate(log):
        y = 62 + 28*i
        out += sq(25, y-5, 10, c["a"], 1, i*.3) + text(48, y+5, tag, c["a"], 13, True) + text(165, y+5, msg, c["fg"], 13)
    return 200, out

def stack(c):
    items = "C C++ Java JavaScript Ruby HTML CSS React Next.js Tailwind Vue Node.js Rails PostgreSQL MySQL MongoDB Firebase Git Linux Figma Postman Arduino".split()
    out = head(c, "stack", "ls ~/stack")
    for i, n in enumerate(items):
        x, y = 20 + (i % 6)*137, 52 + (i // 6)*34
        out += f'<rect x="{x}" y="{y}" width="129" height="26" rx="3" fill="{c["off"]}"/>' + sq(x+9, y+9, 8, c["a"], 1, i*.08) + text(x+25, y+18, n, c["fg"], 13)
    return 195, out

def stats(c, d):
    out = head(c, "stats", "git shortlog --summary")
    if not d:
        return 90, out + text(20, 68, "Waiting for the first workflow run...", c["dim"])
    repos = d["repositories"]; cal = d["contributionsCollection"]["contributionCalendar"]
    nums = [("contributions / yr", cal["totalContributions"]), ("public repos", repos["totalCount"]),
            ("stars", sum(r["stargazerCount"] for r in repos["nodes"])), ("followers", d["followers"]["totalCount"])]
    for i, (k, v) in enumerate(nums):
        out += text(20 + i*210, 75, str(v), c["a"], 28, True) + text(20 + i*210, 95, k, c["dim"], 12)
    langs = {}
    for r in repos["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total = sum(langs.values()) or 1
    for i, (n, s) in enumerate(sorted(langs.items(), key=lambda p: -p[1])[:5]):
        y = 118 + i*20
        out += text(20, y+9, n, c["fg"], 12) + "".join(sq(150 + j*11, y, 9, c["a"] if j < round(s/total*50) else c["off"], 1, j*.02) for j in range(50))
        out += text(712, y+9, f"{s/total:.0%}", c["dim"], 12)
    weeks = cal["weeks"]
    days = [x["contributionCount"] for w in weeks for x in w["contributionDays"]]
    run = 0
    for n in reversed(days if days[-1] else days[:-1]):
        if not n: break
        run += 1
    out += text(20, 245, f"streak: {run} days", c["fg"], 14, True)
    top = max(days) or 1
    for i, w in enumerate(weeks):
        for j, x in enumerate(w["contributionDays"]):
            n = x["contributionCount"]
            out += sq(20 + i*15.5, 260 + j*15.5, 12, c["a"] if n else c["off"], .35 + .65*n/top if n else 1, i*.03)
    return 385, out

def projects(c):
    out = head(c, "projects", "gh repo list")
    for i, (n, l1, l2) in enumerate([("LastMile Carbon", "Carbon-aware delivery", "platform"),
                                     ("AquaBuddy", "E-waste water extraction", "robot prototype"),
                                     ("DSA Journey", "Data structures and", "algorithms practice")]):
        x = 20 + i*276
        out += f'<rect x="{x}" y="50" width="264" height="95" rx="4" fill="{c["off"]}"/>' + sq(x+14, 66, 10, c["a"], 1, i*.3)
        out += text(x+32, 76, n, c["fg"], 15, True) + text(x+14, 105, l1, c["dim"], 13) + text(x+14, 125, l2, c["dim"], 13)
    return 165, out

def footer(c):
    return 75, text(20, 30, "$ git push origin main", c["fg"], 14) + "".join(sq(20 + i*14, 45, 11, c["a"], 1, i*.05) for i in range(60))

data = fetch()
os.makedirs("assets", exist_ok=True)
for mode, c in THEMES.items():
    cards = dict(hero=hero(c, mode == "dark"), about=about(c), stack=stack(c), stats=stats(c, data), projects=projects(c), footer=footer(c))
    for name, (h, body) in cards.items():
        css = "text{font-family:ui-monospace,Consolas,monospace}.p{animation:in .5s both}@keyframes in{from{opacity:0}}"
        with open(f"assets/{name}-{mode}.svg", "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="850" height="{h}" viewBox="0 0 850 {h}"><style>{css}</style><rect width="850" height="{h}" rx="8" fill="{c["bg"]}"/>{body}</svg>')
