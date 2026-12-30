# Michigami

Tweets whether each Michigan football and basketball final score has ever happened before.

`main.py` compares ESPN's schedule with `michigami.db`, adds finished games that are
missing, and tweets the ones played in the last 24 hours. GitHub Actions runs it from
August to April and commits the updated database. GitHub often starts scheduled runs
many hours apart, so a run that finds a game coming up in the next 12 hours stays on until
the game ends, handing over to a new run when it nears GitHub's 6-hour limit.

## GitHub setup
- Under Settings > Secrets and variables > Actions, add `API_KEY`, `API_SECRET`,
  `ACCESS_TOKEN` and `ACCESS_TOKEN_SECRET` from the X developer portal.
- GitHub disables scheduled workflows after 60 days without repository activity, which
  happens every off-season. Re-enable "Michigami Daily Runner" in the Actions tab each August.

## Running locally
- `python -m venv venv && source venv/bin/activate && pip install -r requirements.txt`
- `python main.py --no-tweet` updates the database without tweeting.
- `python main.py --no-tweet --sport basketball --season 2026` fills in one season.
  Football seasons use their first year, basketball seasons their last (2025-26 is 2026).

## Rebuilding the database
- `sqlite3 michigami.db`, then `.read SQL/drop_tables.sql` and `.read SQL/create_tables.sql`
- `python Loaders/football_loader.py` and `python Loaders/basketball_loader.py`
- Fill in later seasons with `main.py` as above (football 2026 on, basketball 2026 on).
