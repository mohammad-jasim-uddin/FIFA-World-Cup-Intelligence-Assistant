import csv
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / 'data/worldcup_summary.csv'

def load_records():
    with DATA_PATH.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def requested_years(query):
    return {int(y) for y in re.findall(r'\b(?:19\d{2}|20\d{2})\b', query)}

def document(row):
    return (f"[{row['year']}] Host: {row['host']}; winner: {row['winner']}; runner-up: {row['runner_up']}; "
            f"Best player: {row['best_player']} ({row['player_award_status']}); goalkeeper: {row['best_goalkeeper']} ({row['goalkeeper_award_status']}); "
            f"Top scorer(s): {row['top_scorer']} — {row['top_scorer_goals']} goals. {row['notes']} "
            f"Sources: {row['source_url']} {row['results_source_url']}")
