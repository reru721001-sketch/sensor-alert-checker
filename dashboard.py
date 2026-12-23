import csv
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
LIMIT = 58
TITLE = "한눈에 보는 공장 온도"


def read_records():
    with (ROOT / "sensor_log.csv").open(encoding="utf-8-sig", newline="") as file:
        return sorted((row["시간"], float(row["온도"])) for row in csv.DictReader(file))


def summarize(records):
    peak_time, peak = max(records, key=lambda pair: pair[1])
    return {
        "기록 수": f"{len(records)}건",
        "평균 온도": f"{mean(t for _, t in records):.1f}°C",
        "최고 온도": f"{peak:.1f}°C ({peak_time})",
        f"경보 횟수({LIMIT}도 초과)": f"{sum(t > LIMIT for _, t in records)}회",
    }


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


if __name__ == "__main__":
    main()
