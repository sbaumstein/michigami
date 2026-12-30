"""Record finished Michigan games in michigami.db and tweet the new ones.

Every run compares ESPN's schedule with the database and adds any finished
game that is missing, so a run that is late or skipped is caught up by the next.

    python main.py                          # current seasons, tweets new results
    python main.py --no-tweet               # current seasons, database only
    python main.py --no-tweet --season 2026 # one season (see README for years)
    python main.py --watch                  # also stay on for a game that is coming up
"""
import argparse
import os
import sqlite3
import sys
import time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import requests

from twitter import michigami_tweet, not_michigami_tweet

DB_FILE = "michigami.db"
MICHIGAN_ID = "130"
EASTERN = ZoneInfo("America/New_York")
SCHEDULE_URL = "https://site.api.espn.com/apis/site/v2/sports/{path}/teams/" + MICHIGAN_ID + "/schedule"
SPORTS = {
    "football": "football/college-football",
    "basketball": "basketball/mens-college-basketball",
}
SEASON_TYPES = (2, 3)  # regular season, postseason

# Only tweet games that started this recently, so catching up on old games
# never posts a burst of stale tweets.
TWEET_WINDOW = timedelta(hours=24)

# GitHub can leave more than 11 hours between scheduled runs, so with --watch a
# run that finds a game on now, or coming up this soon, stays on until it is final.
LOOK_AHEAD = timedelta(hours=12)
WATCH_INTERVAL = timedelta(minutes=3)
# GitHub stops a job after 6 hours. A run that reaches this limit asks the
# workflow to start another one. Must stay below the workflow's timeout-minutes.
WATCH_LIMIT = timedelta(hours=5, minutes=30)
ESPN_TRIES = 5
LONGEST_GAME = timedelta(hours=8)  # stop believing a game is still on after this

# ESPN's name -> the name already used in the database
OPPONENT_NAMES = {
    "McNeese": "McNeese State",
    "Miami (OH)": "Miami (Ohio)",
    "UConn": "Connecticut",
    "USC": "Southern California",
}

BIG_TEN = {
    "Illinois", "Indiana", "Iowa", "Maryland", "Michigan State", "Minnesota",
    "Nebraska", "Northwestern", "Ohio State", "Oregon", "Penn State", "Purdue",
    "Rutgers", "Southern California", "UCLA", "Washington", "Wisconsin",
}


def current_season(sport, today):
    """ESPN names a football season by its first year, a basketball one by its last."""
    if sport == "football":
        return today.year if today.month >= 7 else today.year - 1
    return today.year + 1 if today.month >= 7 else today.year


def event_type(sport, competition):
    """Describe the game in the wording the database already uses."""
    headline = " ".join(n.get("headline", "") for n in competition.get("notes", []))
    lower = headline.lower()
    if sport == "basketball":
        if "ncaa" in lower or "men's basketball championship" in lower:
            return "NCAA Tourney"
        if "big ten" in lower and "tournament" in lower:
            return "Big Ten Tourney"
        return "Regular Season"
    if "big ten" in lower and "championship" in lower:
        return "Big Ten Championship"
    if "bowl" in lower or "playoff" in lower:
        return headline
    return "Regular Season Game"


def parse_game(sport, event):
    """Turn one ESPN event into a game, or None if it has not finished."""
    competition = event["competitions"][0]
    status = competition["status"]["type"]
    # Postponed and canceled games are also "completed" on some feeds.
    if not status.get("completed") or status.get("name") not in ("STATUS_FINAL", "STATUS_FULL_TIME"):
        return None

    michigan = opponent = None
    for team in competition["competitors"]:
        if str(team["team"]["id"]) == MICHIGAN_ID:
            michigan = team
        else:
            opponent = team

    name = opponent["team"].get("location") or opponent["team"]["displayName"]
    name = OPPONENT_NAMES.get(name, name)
    kind = event_type(sport, competition)
    regular = kind.startswith("Regular Season")
    start = datetime.fromisoformat(event["date"].replace("Z", "+00:00"))
    return {
        "start": start,
        "date": start.astimezone(EASTERN).date().isoformat(),
        "michigan_score": int(michigan["score"]["value"]),
        "opponent_score": int(opponent["score"]["value"]),
        "opponent_name": name,
        "event_type": kind,
        "conference_game": "Yes" if regular and name in BIG_TEN else "No",
    }


def fetch_events(sport, season):
    """Every game on Michigan's schedule for a season, as ESPN describes it."""
    events = {}
    for season_type in SEASON_TYPES:
        response = requests.get(
            SCHEDULE_URL.format(path=SPORTS[sport]),
            params={"season": season, "seasontype": season_type},
            timeout=30,
        )
        response.raise_for_status()
        for event in response.json().get("events", []):
            events[event["id"]] = event
    return list(events.values())


def fetch_games(sport, season):
    """All finished Michigan games in a season, oldest first."""
    return finished_games(sport, fetch_events(sport, season))


def finished_games(sport, events):
    games = [parse_game(sport, event) for event in events]
    return sorted((game for game in games if game), key=lambda game: game["start"])


def worth_watching(events, now):
    """Is a game on now or coming up soon?"""
    for event in events:
        status = event["competitions"][0]["status"]["type"]
        start = datetime.fromisoformat(event["date"].replace("Z", "+00:00"))
        # timeValid is false while the start time is still to be announced.
        scheduled = status.get("name") == "STATUS_SCHEDULED" and event.get("timeValid", True)
        if (status.get("state") == "in" or scheduled) and -LOOK_AHEAD < now - start < LONGEST_GAME:
            return True
    return False


def add_game(connection, sport, game):
    """Insert a game. Returns False if that date is already recorded."""
    # Matching on the date alone means a renamed opponent is not added twice.
    if connection.execute(f"SELECT 1 FROM {sport} WHERE GameDate = ?", (game["date"],)).fetchone():
        return False
    connection.execute(
        f"""
        INSERT INTO {sport}
            (MichiganScore, OpponentScore, OpponentName, EventType, ConferenceGame, GameDate)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            game["michigan_score"], game["opponent_score"], game["opponent_name"],
            game["event_type"], game["conference_game"], game["date"],
        ),
    )
    connection.commit()
    return True


def tweet_game(connection, sport, game):
    score = (game["michigan_score"], game["opponent_score"])
    times, earliest, most_recent = connection.execute(
        f"""
        SELECT COUNT(*), MIN(GameDate), MAX(GameDate) FROM {sport}
        WHERE MichiganScore = ? AND OpponentScore = ? AND GameDate < ?
        """,
        (*score, game["date"]),
    ).fetchone()
    if times == 0:
        unique = connection.execute(
            f"SELECT COUNT(*) FROM (SELECT DISTINCT MichiganScore, OpponentScore FROM {sport})"
        ).fetchone()[0]
        michigami_tweet(*score, game["opponent_name"], unique, sport)
    else:
        not_michigami_tweet(*score, game["opponent_name"], times, most_recent, earliest, sport)


def sync(connection, sport, events, tweet):
    """Record finished games that are missing. Returns how many were added."""
    added = 0
    for game in finished_games(sport, events):
        if not add_game(connection, sport, game):
            continue
        added += 1
        print(f"Added {sport} {game['date']}: Michigan {game['michigan_score']}, "
              f"{game['opponent_name']} {game['opponent_score']} ({game['event_type']})")
        if tweet and datetime.now(timezone.utc) - game["start"] < TWEET_WINDOW:
            tweet_game(connection, sport, game)
    return added


def watch(connection, sports, tweet):
    """Record results, staying on while a game is on or coming up.

    Returns True if another run should take over, because a game is still to be
    watched when this one has to stop.
    """
    deadline = datetime.now(timezone.utc) + WATCH_LIMIT
    expecting = dict.fromkeys(sports, False)
    failures = dict.fromkeys(sports, 0)
    while True:
        added = 0
        for sport in sports:
            try:
                events = fetch_events(sport, current_season(sport, datetime.now(EASTERN).date()))
            except (requests.RequestException, ValueError) as error:
                failures[sport] += 1
                print(f"ESPN did not answer for {sport}: {error!r}")
                # Keep trying during a game; otherwise fail so GitHub reports it.
                if failures[sport] >= ESPN_TRIES and not any(expecting.values()):
                    raise
                continue
            failures[sport] = 0
            added += sync(connection, sport, events, tweet)
            expecting[sport] = worth_watching(events, datetime.now(timezone.utc))
        # Stop after a new result so the workflow saves it right away.
        if added:
            return any(expecting.values())
        if not any(expecting.values()) and not any(failures.values()):
            print("No new games, and none coming up soon")
            return False
        if datetime.now(timezone.utc) + WATCH_INTERVAL > deadline:
            return any(expecting.values())
        time.sleep(WATCH_INTERVAL.total_seconds())


def request_another_run():
    """Tell the workflow, through GitHub's output file, to start the next run."""
    print("A game is still to come, so another run takes over")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as file:
            file.write("run_again=true\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--no-tweet", action="store_true", help="only update the database")
    parser.add_argument("--season", type=int, help="ESPN season year (default: the current season)")
    parser.add_argument("--sport", choices=SPORTS, help="only this sport (default: both)")
    parser.add_argument("--watch", action="store_true", help="stay on for a game that is on or coming up")
    args = parser.parse_args()
    if args.watch and args.season:
        parser.error("--watch only works with the current season")

    today = datetime.now(EASTERN).date()
    failed = False
    sports = [args.sport] if args.sport else list(SPORTS)
    connection = sqlite3.connect(DB_FILE)
    if args.watch:
        try:
            if watch(connection, sports, not args.no_tweet):
                request_another_run()
        except Exception as error:
            print(f"Error while watching: {error!r}")
            failed = True
    else:
        for sport in sports:
            season = args.season or current_season(sport, today)
            try:
                added = sync(connection, sport, fetch_events(sport, season), not args.no_tweet)
                print(f"{sport} {season}: {added} new game(s)")
            except Exception as error:
                # Still do the other sport, but fail the run so GitHub reports it.
                print(f"Error updating {sport}: {error!r}")
                failed = True
    connection.close()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
