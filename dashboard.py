import csv
from datetime import datetime
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
LIMIT = 58
TITLE = "한눈에 보는 공장 온도"


def read_records():
    with (ROOT / "sensor_log.csv").open(encoding="utf-8-sig", newline="") as file:
        return sorted((datetime.strptime(row["시간"], "%H:%M").strftime("%H:%M"), float(row["온도"])) for row in csv.DictReader(file))


def summarize(records):
    peak_time, peak = max(records, key=lambda pair: pair[1])
    return {
        "기록 수": f"{len(records)}건",
        "평균 온도": f"{mean(t for _, t in records):.1f}°C",
        "최고 온도": f"{peak:.1f}°C ({peak_time})",
        f"경보 횟수({LIMIT}도 초과)": f"{sum(t > LIMIT for _, t in records)}회",
    }


def report(records, summary):
    cards = "".join(f"<article>{label}<strong>{val}</strong></article>"
                    for label, val in summary.items())
    bars, rows = [], []
    scale = max(20, max(t for _, t in records) - 45)
    for time, t in records:
        alert = t > LIMIT
        style = "alert" if alert else ""
        width = max(0, t - 45) / scale * 100
        bars.append(f'<div class="bar {style}">{time}<div class="track">'
                    f'<div style="width:{width}%"></div></div><b>{t:.1f}°C</b></div>')
        rows.append(f'<tr class="{style}"><td>{time}</td><td>{t:.1f}°C</td>'
                    f'<td>{"경보" if alert else "정상"}</td></tr>')
    css = """
    *{box-sizing:border-box}body{background:#eff3f9;color:#142c49;margin:4% auto;
    width:min(94%,1060px);font:15px 'Malgun Gothic',sans-serif;font-variant-numeric:tabular-nums}
    header{color:#2459ca;font-weight:bold;letter-spacing:3px;font-size:12px}
    h1{margin:8px 0 26px}main,section{display:grid;gap:14px}
    main{grid-template-columns:repeat(4,1fr)}section{grid-template-columns:1.6fr 1fr;margin-top:16px}
    article,aside{background:white;border-radius:17px;padding:23px;border:1px solid #dde6f2}
    strong{display:block;font-size:21px;margin-top:9px}article:last-child strong,.alert{color:#c52640}
    h2{font-size:18px;margin:0 0 18px}.bar{display:grid;grid-template-columns:50px 1fr 61px;
    align-items:center;gap:8px;height:39px}b{text-align:right}.track{background:#eef3fb;border-radius:5px}
    .track div{height:15px;background:#3266da;border-radius:5px}.alert .track div{background:#ed4559}
    small{color:#516782}table{width:100%;text-align:left;border-collapse:collapse}
    td,th{padding:9px 3px;border-bottom:1px solid #edf1f8}th{color:#60708a}
    @media(max-width:850px){main{grid-template-columns:1fr 1fr}section{grid-template-columns:1fr}
    article,aside{padding:14px}strong{font-size:17px}}
    """
    html = f"""<!doctype html><html lang="ko"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{TITLE}</title><style>{css}</style><body>
    <header>FACTORY / TEMPERATURE</header><h1>{TITLE}</h1><main>{cards}</main>
    <section><aside><h2>시간별 온도</h2>{''.join(bars)}
    <p><small>막대 시작점 45°C · 58°C를 넘으면 빨간색으로 표시</small></p></aside>
    <aside><h2>전체 기록</h2><table><tr><th>시간</th><th>온도</th><th>상태</th></tr>
    {''.join(rows)}</table></aside></section></body></html>"""
    (ROOT / "report.html").write_text(html, encoding="utf-8")



def main():
    records = read_records()
    print(TITLE)
    if not records:
        print("기록이 없습니다.")
        return
    summary = summarize(records)
    for label, value in summary.items():
        print(f"{label}: {value}")
    print("\n시간별 온도")
    for time, temp in records:
        bar = "■" * max(0, int(temp - 45))
        warning = " 경보" if temp > LIMIT else ""
        print(f"{time} {temp:4.1f}°C {bar}{warning}")
    report(records, summary)


if __name__ == "__main__":
    main()
