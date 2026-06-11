from flask import Flask, render_template, jsonify
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

STREAM_API_BASE = os.getenv("STREAM_API_BASE")
STREAM_SKEY = os.getenv("STREAM_SKEY")

NAME_MAP = {
    "世界杯": "World Cup",
    "墨西哥": "Mexico",
    "南非": "South Africa",
    "韩国": "South Korea",
    "捷克": "Czech Republic",
    "加拿大": "Canada",
    "波黑": "Bosnia and Herzegovina",
    "美国": "United States",
    "巴拉圭": "Paraguay"
}


def to_english(value):
    return NAME_MAP.get(value, value or "")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/matches")
def get_matches():
    try:
        url = f"{STREAM_API_BASE}/api/fb/jc/schedule"

        response = requests.post(
            url,
            params={"skey": STREAM_SKEY},
            timeout=15
        )

        result = response.json()

        if result.get("code") != 600:
            return jsonify({
                "success": False,
                "message": result.get("msg", "API error"),
                "code": result.get("code")
            }), 400

        matches = []

        for match in result.get("data", []):
            live_list = []

            for live in match.get("live", []):
                live_url = live.get("url", "")

                # Try English player UI for VOM links
                live_url = live_url.replace("lang=zh", "lang=en")

                live_list.append({
                    "url": live_url,
                    "vformat": live.get("vformat"),
                    "sort": live.get("sort")
                })

            matches.append({
                "match_id": match.get("match_id"),
                "league_name": to_english(match.get("league_name")),
                "jc_num": match.get("jc_num"),
                "match_time": match.get("match_time"),
                "home_name": to_english(match.get("home_name")),
                "away_name": to_english(match.get("away_name")),
                "home_logo": match.get("home_logo"),
                "away_logo": match.get("away_logo"),
                "live": live_list
            })

        return jsonify({
            "success": True,
            "server_time": result.get("time"),
            "message": result.get("msg"),
            "matches": matches
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": "Failed to fetch matches",
            "error": str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)