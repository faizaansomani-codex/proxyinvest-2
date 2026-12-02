"""Export adjusted prices and exchange sessions from a BaoStock research archive."""
import argparse
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path

import duckdb


def export(database, destination, as_of, years):
    if years < 5:
        raise ValueError("The research fit requires at least five years.")
    start = as_of.replace(year=as_of.year - years, day=28 if as_of.month == 2 and as_of.day == 29 else as_of.day)
    destination.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(database), read_only=True) as connection:
        last_session = connection.execute(
            "SELECT max(calendar_date) FROM trade_calendar WHERE is_trading_day = 1"
        ).fetchone()[0]
        if last_session is None or as_of > last_session:
            raise ValueError("The archive does not cover the requested end date.")

        connection.execute(
            """CREATE TEMP TABLE candidate_stocks AS
            SELECT security_id, upper(replace(baostock_code, '.', '')) AS symbol
            FROM security_master
            WHERE status = 1 AND list_date <= ?
              AND ((exchange = 'SSE' AND regexp_full_match(symbol, '(600|601|603|605|688)[0-9]{3}'))
                OR (exchange = 'SZSE' AND regexp_full_match(symbol, '(000|001|002|003|300|301)[0-9]{3}')))""",
            [as_of],
        )
        connection.execute(
            """CREATE TEMP TABLE sessions AS
            SELECT calendar_date AS date FROM trade_calendar
            WHERE is_trading_day = 1 AND calendar_date BETWEEN ? AND ?""",
            [start - timedelta(days=14), as_of],
        )
        connection.execute(
            """CREATE TEMP TABLE adjusted_prices AS
            SELECT b.trade_date AS date, c.symbol,
                   b.close * coalesce(f.back_factor, 1) AS adjusted_close,
                   b.pctChg / 100 AS reference_return
            FROM bars b
            JOIN candidate_stocks c USING (security_id)
            JOIN sessions s ON s.date = b.trade_date
            ASOF LEFT JOIN adj_factors f
                ON b.security_id = f.security_id AND b.trade_date >= f.ex_date
            WHERE b.adjustflag = '3' AND b.close > 0 AND isfinite(b.close)
              AND (f.back_factor IS NULL OR (f.back_factor > 0 AND isfinite(f.back_factor)))"""
        )
        connection.execute(
            """COPY (
                SELECT date, symbol, adjusted_close FROM adjusted_prices ORDER BY symbol, date
            ) TO ? (HEADER, FORMAT CSV)""",
            [str(destination / "china.csv")],
        )
        connection.execute(
            """COPY (
                WITH checks AS (
                    SELECT symbol, reference_return,
                           adjusted_close / lag(adjusted_close) OVER (
                               PARTITION BY symbol ORDER BY date
                           ) - 1 AS adjusted_return,
                           date, lag(date) OVER (PARTITION BY symbol ORDER BY date) AS prior_date
                    FROM adjusted_prices
                ), calendar AS (
                    SELECT date, lag(date) OVER (ORDER BY date) AS prior_date FROM sessions
                )
                SELECT DISTINCT checks.symbol,
                    'Adjustment return differs from source reference return by more than 2%' AS reason
                FROM checks JOIN calendar USING (date, prior_date)
                WHERE checks.date >= ? AND abs(adjusted_return - reference_return) > .02
                ORDER BY checks.symbol
            ) TO ? (HEADER, FORMAT CSV)""",
            [start, str(destination / "china-quality-exclusions.csv")],
        )
        connection.execute(
            "COPY (SELECT date FROM sessions ORDER BY date) TO ? (HEADER, FORMAT CSV)",
            [str(destination / "china-sessions.csv")],
        )
        print("Archive candidates:", connection.execute("SELECT count(*) FROM candidate_stocks").fetchone()[0])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("database", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--as-of", type=date.fromisoformat, required=True)
    cli.add_argument("--years", type=int, default=5)
    cli.add_argument("--sha256", help="Expected SHA-256 of the archive.")
    args = cli.parse_args()
    if args.sha256:
        digest = sha256()
        with args.database.open("rb") as file:
            for block in iter(lambda: file.read(1024 * 1024), b""):
                digest.update(block)
        if digest.hexdigest() != args.sha256.lower():
            cli.error("The archive checksum does not match.")
    export(args.database, args.destination, args.as_of, args.years)
