"""Gera o gráfico de contribuições no estilo nativo do GitHub (escuro e claro)."""
import json, os, sys, urllib.request
from datetime import date

USER = os.environ.get("GH_USER", "devcabo")
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist"
TOKEN = os.environ["GITHUB_TOKEN"]

Q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}"""
req = urllib.request.Request("https://api.github.com/graphql",
    data=json.dumps({"query": Q, "variables": {"u": USER}}).encode(),
    headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]

THEMES = {
    "dark":  {"levels": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"], "text": "#7d8590", "title": "#e6edf3", "stroke": "rgba(255,255,255,0.05)"},
    "light": {"levels": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"], "text": "#57606a", "title": "#1f2328", "stroke": "rgba(27,31,35,0.06)"},
}
LV = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
C, G, X0, Y0 = 10, 3, 34, 46  # célula, espaço, margem esquerda, topo da grade
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"

def svg(t):
    weeks = cal["weeks"]
    w = X0 + len(weeks) * (C + G) + 10
    h = Y0 + 7 * (C + G) + 34
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">']
    p.append(f'<text x="{X0}" y="18" font-size="14" fill="{t["title"]}">{cal["totalContributions"]} contribuições no último ano</text>')
    last = None
    for i, wk in enumerate(weeks):
        m = date.fromisoformat(wk["contributionDays"][0]["date"]).month
        if m != last and i < len(weeks) - 2:
            p.append(f'<text x="{X0 + i * (C + G)}" y="{Y0 - 8}" font-size="10" fill="{t["text"]}">{MESES[m - 1]}</text>')
        last = m
        for d in wk["contributionDays"]:
            x, y = X0 + i * (C + G), Y0 + d["weekday"] * (C + G)
            p.append(f'<rect x="{x}" y="{y}" width="{C}" height="{C}" rx="2" fill="{t["levels"][LV[d["contributionLevel"]]]}" stroke="{t["stroke"]}">'
                     f'<title>{d["contributionCount"]} em {d["date"]}</title></rect>')
    for wd, lab in ((1, "seg"), (3, "qua"), (5, "sex")):
        p.append(f'<text x="0" y="{Y0 + wd * (C + G) + 9}" font-size="10" fill="{t["text"]}">{lab}</text>')
    ly = Y0 + 7 * (C + G) + 12
    lx = w - 10 - 5 * (C + G) - 34
    p.append(f'<text x="{lx - 40}" y="{ly + 9}" font-size="10" fill="{t["text"]}">Menos</text>')
    for k, col in enumerate(t["levels"]):
        p.append(f'<rect x="{lx + k * (C + G)}" y="{ly}" width="{C}" height="{C}" rx="2" fill="{col}" stroke="{t["stroke"]}"/>')
    p.append(f'<text x="{lx + 5 * (C + G) + 4}" y="{ly + 9}" font-size="10" fill="{t["text"]}">Mais</text>')
    p.append("</svg>")
    return "\n".join(p)

os.makedirs(OUT, exist_ok=True)
for name, t in THEMES.items():
    with open(f"{OUT}/contrib-{name}.svg", "w", encoding="utf-8") as f:
        f.write(svg(t))
print(cal["totalContributions"])
