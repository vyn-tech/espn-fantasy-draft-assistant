"""Cleans FantasyPros rankings for the draft assistant."""

import csv
import re
from config import VBD_RANKINGS, RANKINGS


INPUT_FILE = VBD_RANKINGS
OUTPUT_FILE = RANKINGS


def clean_player_name(name: str) -> str:
    """Normalize player names to match players.csv naming."""

    name = name.strip()

    # Remove common suffixes.
    name = re.sub(
        r"\s+(Jr\.?|Sr\.?|II|III|IV)$",
        "",
        name,
        flags=re.IGNORECASE,
    )

    return name.strip()


def extract_player_and_team(player_value: str) -> tuple[str, str]:
    """
    Split the FantasyPros player field into player name and NFL team.

    Example:
        "Jahmyr Gibbs (DET)"
        -> ("Jahmyr Gibbs", "DET")

        "James Cook III (BUF)"
        -> ("James Cook", "BUF")
    """

    player_value = player_value.strip()

    match = re.match(
        r"^(.*?)\s+\(([A-Z]{2,3})\)$",
        player_value,
    )

    if match:
        player_name = clean_player_name(
            match.group(1)
        )

        team = match.group(2)

        return player_name, team

    # Fallback if no team is found.
    return clean_player_name(player_value), ""


def extract_position(pos: str) -> tuple[str, int | None]:
    """
    Split position into position and positional rank.

    Examples:
        RB1  -> ("RB", 1)
        WR12 -> ("WR", 12)
        TE5  -> ("TE", 5)
        DST3 -> ("DST", 3)
    """

    pos = pos.strip()

    match = re.match(
        r"([A-Z/]+)(\d+)",
        pos,
    )

    if match:
        position = match.group(1)
        position_rank = int(match.group(2))

        return position, position_rank

    return pos, None


def clean_rankings():
    """Clean FantasyPros VBD rankings and save them to rankings.csv."""

    cleaned_rows = []

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8-sig",
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            player_value = (
                row.get("Player") or ""
            ).strip()

            # Skip empty/non-player rows.
            if not player_value:
                continue

            player_name, team = extract_player_and_team(
                player_value
            )

            # Skip anything that still does not have a valid name.
            if not player_name:
                continue

            pos_value = (
                row.get("POS") or ""
            ).strip()

            position, position_rank = extract_position(
                pos_value
            )

            cleaned_rows.append(
                {
                    "rank": (
                        row.get("Rank") or ""
                    ).strip(),

                    "player": player_name,

                    "team": team,

                    "position": position,

                    "position_rank": position_rank,

                    "vbd": (
                        row.get("VBD") or ""
                    ).strip(),

                    "vorp": (
                        row.get("VORP") or ""
                    ).strip(),

                    "vols": (
                        row.get("VOLS") or ""
                    ).strip(),

                    "adp": (
                        row.get("ADP") or ""
                    ).strip(),

                    "vs_adp": (
                        row.get("vs ADP") or ""
                    ).strip(),
                }
            )

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        fieldnames = [
            "rank",
            "player",
            "team",
            "position",
            "position_rank",
            "vbd",
            "vorp",
            "vols",
            "adp",
            "vs_adp",
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(cleaned_rows)

    print(
        f"Cleaned {len(cleaned_rows)} rankings "
        f"and saved them to {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    clean_rankings()