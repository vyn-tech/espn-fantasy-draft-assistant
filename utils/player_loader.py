"""Download and save current NFL player data from Sleeper."""

import csv
import requests


SLEEPER_PLAYERS_URL = "https://api.sleeper.app/v1/players/nfl"

# Fantasy-relevant positions we care about for matching.
FANTASY_POSITIONS = {"QB", "RB", "WR", "TE", "K"}


def download_players() -> dict:
    """Download all NFL player data from Sleeper."""

    response = requests.get(
        SLEEPER_PLAYERS_URL,
        timeout=30,
    )

    response.raise_for_status()

    return response.json()


def save_players_csv(
    players: dict,
    output_file: str = "players.csv",
) -> None:
    """Save active fantasy-relevant NFL players to a CSV file."""

    rows = []

    for player_id, player_data in players.items():

        # Skip inactive players.
        if not player_data.get("active"):
            continue

        position = player_data.get("position")

        # Skip positions we don't need for fantasy drafting.
        if position not in FANTASY_POSITIONS:
            continue

        team = player_data.get("team")

        # Skip players without an NFL team.
        if not team:
            continue

        full_name = player_data.get("full_name")

        # Skip records without a usable player name.
        if not full_name:
            continue

        rows.append(
            {
                "player_id": player_id,
                "player": full_name,
                "position": position,
                "team": player_data.get("team") or "",
            }
        )

    # Sort alphabetically so the file is easy to inspect.
    rows.sort(key=lambda row: row["player"])

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "player_id",
                "player",
                "position",
                "team",
            ],
        )

        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} players to {output_file}")


def main():
    """Download NFL players and create players.csv."""

    print("Downloading NFL players from Sleeper...")

    players = download_players()

    save_players_csv(players)


if __name__ == "__main__":
    main()