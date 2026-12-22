"""Local history of completed games, newest first when displayed."""
import json
from datetime import datetime
from pathlib import Path

HISTORY = Path.home() / ".swintus" / "history.jsonl"


def save_result(names, winner, mode, path=HISTORY, *, replay=None):
    record = dict(time=datetime.now().isoformat(timespec="seconds"),
                  players=names, winner=winner, mode=mode)
    if replay:
        record["replay"] = replay
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")


def load_history(path=HISTORY):
    records = []
    if not path.exists():
        return records
    with path.open(encoding="utf-8", errors="replace") as file:
        for line in file:
            try:
                row = json.loads(line)
                if (isinstance(row, dict) and isinstance(row.get("players"), list)
                        and all(isinstance(name, str) for name in row["players"])
                        and all(isinstance(row.get(k), str) for k in ("time", "winner", "mode"))
                        and row["winner"] in row["players"]):
                    records.append(row)
            except json.JSONDecodeError:
                continue
    return records


def player_trend(records, name):
    """Return wins and the cumulative percentage after each appearance."""
    wins, rates = 0, []
    for row in records:
        if name in row["players"]:
            wins += row["winner"] == name
            rates.append(100 * wins / (len(rates) + 1))
    return wins, rates
