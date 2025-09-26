from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import json
import os
from scoring import calculate_net_scores, best_ball_score, match_play_result

app = Flask(__name__)
PLAYER_FILE = "player_data.csv"
SCORES_FILE = "scores.csv"
COURSE_FILE = "courses.json"

players_df = pd.read_csv(PLAYER_FILE)
with open(COURSE_FILE) as f:
    courses = json.load(f)
player_handicaps = players_df.set_index("Player")["Handicap"].to_dict()

if not os.path.exists(SCORES_FILE):
    pd.DataFrame(columns=["Day", "Session", "Course", "GameType", "Players", "Scores"]).to_csv(SCORES_FILE, index=False)

@app.route("/")
def index():
    players = players_df[["Player", "Handicap"]].to_dict(orient="records")
    course_names = list(courses.keys())
    return render_template("index.html", players=players, course_names=course_names)

@app.route("/get_course/<course>")
def get_course(course):
    holes = courses.get(course, {}).get("holes", [])
    for i, h in enumerate(holes):
        h["number"] = i + 1
    return {"holes": holes}

@app.route("/submit", methods=["POST"])
def submit():
    day = request.form["day"]
    session = request.form["session"]
    course = request.form["course"]
    game_type = request.form["game_type"]
    p1 = request.form["player1"]
    p2 = request.form["player2"]
    p3 = request.form["player3"]
    p4 = request.form["player4"]

    scores = []
    for i in range(1, 19):
        scores.append({
            "hole": i,
            "p1": int(request.form.get(f"p1_hole_{i}", 0)),
            "p2": int(request.form.get(f"p2_hole_{i}", 0)),
            "p3": int(request.form.get(f"p3_hole_{i}", 0)),
            "p4": int(request.form.get(f"p4_hole_{i}", 0))
        })

    record = {
        "Day": day,
        "Session": session,
        "Course": course,
        "GameType": game_type,
        "Players": f"{p1}, {p2}, {p3}, {p4}",
        "Scores": str(scores)
    }

    pd.DataFrame([record]).to_csv(SCORES_FILE, mode="a", index=False, header=False)
    return redirect(url_for("index"))

@app.route("/leaderboard")
def leaderboard():
    if not os.path.exists(SCORES_FILE):
        return render_template("leaderboard.html", data=[])

    df = pd.read_csv(SCORES_FILE)
    rows = []
    for _, row in df.iterrows():
        scores = eval(row["Scores"])
        p_names = row["Players"].split(", ")
        gross = {p: [h[p.lower()] for h in scores] for p in p_names}
        net = {p: calculate_net_scores(gross[p], player_handicaps.get(p, 0.0)) for p in p_names}
        total_gross = sum(sum(v) for v in gross.values())
        total_net = sum(sum(v) for v in net.values())

        if row["GameType"] == "Best Ball":
            team1 = [min(net[p_names[0]][i], net[p_names[1]][i]) for i in range(18)]
            team2 = [min(net[p_names[2]][i], net[p_names[3]][i]) for i in range(18)]
            result = best_ball_score(team1, team2)
        elif row["GameType"] == "Match Play":
            result1 = match_play_result(net[p_names[0]], net[p_names[2]])
            result2 = match_play_result(net[p_names[1]], net[p_names[3]])
            result = f"{result1} | {result2}"
        else:
            result = "N/A"

        rows.append({
            "Day": row["Day"],
            "Session": row["Session"],
            "Course": row["Course"],
            "GameType": row["GameType"],
            "Players": row["Players"],
            "Gross": total_gross,
            "Net": total_net,
            "Result": result
        })

    return render_template("leaderboard.html", data=rows)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
