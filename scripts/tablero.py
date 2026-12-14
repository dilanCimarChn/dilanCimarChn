"""Genera dist/tablero.svg: un tablero de "salidas" con mis repos tocados hace poco.

Solo usa la librería estándar. Lo corre el workflow una vez al día.
"""

import json
import os
import sys
import urllib.request
from datetime import datetime, timezone, timedelta
from xml.sax.saxutils import escape

USER = os.environ.get("GH_USER", "dilanCimarChn")
TOKEN = os.environ.get("GH_TOKEN", "")
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist/tablero.svg"
LA_PAZ = timezone(timedelta(hours=-4))
SKIP = {USER.lower()}
FILAS = 6

COLORES = {
    "Python": "#3572A5",
    "TypeScript": "#3178C6",
    "JavaScript": "#D4B12A",
    "Dart": "#00B4AB",
    "HTML": "#E34C26",
    "CSS": "#663399",
}
MESES = "ene feb mar abr may jun jul ago sep oct nov dic".split()


def repos():
    url = f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=40&type=owner"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.load(r)
    data = [x for x in data if not x["fork"] and x["language"] and x["name"].lower() not in SKIP]
    return data[:FILAS]


def estado(pushed, ahora):
    dias = (ahora - pushed).days
    if dias <= 7:
        return "en curso", "#2E7D4F"
    if dias <= 60:
        return "a tiempo", "#5A534B"
    return "en pausa", "#A39A8C"


def fecha(d):
    return f"{d.day:02d} {MESES[d.month - 1]}"


def main():
    ahora = datetime.now(LA_PAZ)
    filas = []
    for i, r in enumerate(repos()):
        pushed = datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")).astimezone(LA_PAZ)
        y = 104 + i * 30
        lang = r["language"] or "—"
        color = COLORES.get(lang, "#A39A8C")
        txt, col = estado(pushed, ahora)
        nombre = escape(r["name"][:30])
        filas.append(
            f'<g>'
            f'<text x="36" y="{y}" fill="#8A8173">{fecha(pushed)}</text>'
            f'<text x="120" y="{y}" fill="#2A2622">{nombre}</text>'
            f'<circle cx="510" cy="{y - 4}" r="4.5" fill="{color}"/>'
            f'<text x="522" y="{y}" fill="#5A534B">{escape(lang)}</text>'
            f'<text x="824" y="{y}" fill="{col}" text-anchor="end">{txt}</text></g>'
        )
    alto = 104 + len(filas) * 30 + 10
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="{alto}" viewBox="0 0 860 {alto}" role="img" aria-label="Repositorios en los que trabajé últimamente">
<rect width="860" height="{alto}" rx="14" fill="#F6F1E7"/>
<g font-family="Consolas,Menlo,monospace" font-size="14">
<text x="36" y="44" fill="#2A2622" font-family="Georgia,'Times New Roman',serif" font-size="20">próximas salidas</text>
<text x="824" y="44" fill="#8A8173" font-size="12" text-anchor="end">actualizado {fecha(ahora)} {ahora:%H:%M}</text>
<circle cx="194" cy="38" r="4" fill="#C8312F"><animate attributeName="opacity" values="1;.15;1" dur="1.6s" repeatCount="indefinite"/></circle>
<g font-size="11" fill="#A39A8C" letter-spacing="1"><text x="36" y="74">FECHA</text><text x="120" y="74">DESTINO</text><text x="510" y="74">LÍNEA</text><text x="824" y="74" text-anchor="end">ESTADO</text></g>
<line x1="36" y1="84" x2="824" y2="84" stroke="#D9D2C4"/>
{chr(10).join(filas)}
</g>
</svg>
"""
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"{OUT}: {len(filas)} filas")


if __name__ == "__main__":
    main()
