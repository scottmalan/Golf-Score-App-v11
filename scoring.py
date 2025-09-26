import math

def allocate_strokes(handicap, num_holes=18):
    strokes = [0] * num_holes
    full_strokes = int(handicap)
    for i in range(full_strokes):
        strokes[i % num_holes] += 1
    return strokes

def calculate_net_scores(gross_scores, handicap):
    strokes = allocate_strokes(handicap)
    return [max(g - s, 1) for g, s in zip(gross_scores, strokes)]

def best_ball_score(net_team1, net_team2):
    team1_best = min(net_team1)
    team2_best = min(net_team2)
    if team1_best < team2_best:
        return "Team 1 Wins"
    elif team2_best < team1_best:
        return "Team 2 Wins"
    else:
        return "Tie"

def match_play_result(p1_nets, p2_nets):
    p1_holes = sum(1 for a, b in zip(p1_nets, p2_nets) if a < b)
    p2_holes = sum(1 for a, b in zip(p1_nets, p2_nets) if a > b)
    ties = 18 - p1_holes - p2_holes
    if p1_holes > p2_holes:
        return f"P1 Wins {p1_holes - p2_holes} up"
    elif p2_holes > p1_holes:
        return f"P2 Wins {p2_holes - p1_holes} up"
    else:
        return "Tie"
