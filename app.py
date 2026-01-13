from flask import Flask, jsonify
import sqlite3
import requests

app = Flask(__name__)
DB_NAME = "weather.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS areas (
        code TEXT PRIMARY KEY,
        name TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS forecasts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        area_code TEXT,
        date TEXT,
        weather TEXT
    )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def index():
    return """
<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <title>天気予報アプリ</title>
</head>
<body>
  <h1>天気予報アプリ（気象庁API + SQLite）</h1>

  <select id="areaSelect">
    <option value="">-- 地域を選択 --</option>
  </select>

  <div id="weather"></div>

  <script>
    const areaSelect = document.getElementById("areaSelect");
    const weatherDiv = document.getElementById("weather");

    fetch("/areas")
      .then(res => res.json())
      .then(data => {
        for (const code in data) {
          const option = document.createElement("option");
          option.value = code;
          option.textContent = data[code];
          areaSelect.appendChild(option);
        }
      });

    areaSelect.addEventListener("change", () => {
      const code = areaSelect.value;
      if (!code) return;

      fetch(`/forecast/${code}`)
        .then(res => res.json())
        .then(data => {
          weatherDiv.innerHTML = `
            <p>日付：${data.date}</p>
            <p>天気：${data.weather}</p>
          `;
        });
    });
  </script>
</body>
</html>
"""


@app.route("/areas")
def areas():
    url = "https://www.jma.go.jp/bosai/common/const/area.json"
    data = requests.get(url).json()
    offices = data["offices"]

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    for code, info in offices.items():
        cur.execute(
            "INSERT OR IGNORE INTO areas VALUES (?, ?)",
            (code, info["name"])
        )

    conn.commit()
    conn.close()

    return jsonify({code: info["name"] for code, info in offices.items()})


@app.route("/forecast/<area_code>")
def forecast(area_code):
    url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{area_code}.json"
    data = requests.get(url).json()

    forecast = data[0]["timeSeries"][0]
    date = forecast["timeDefines"][0]
    weather = forecast["areas"][0]["weathers"][0]

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO forecasts (area_code, date, weather) VALUES (?, ?, ?)",
        (area_code, date, weather)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "date": date,
        "weather": weather
    })


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
