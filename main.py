"""Entry point for the ESPN Fantasy Draft Assistant."""

import csv

from draft_state import DraftState
from recommender import Recommender
from screen_reader import ScreenReader
from ui.draft_gui import DraftGUI
from utils.player_matcher import PlayerMatcher

from config import(
    RANKINGS,
    PLAYERS
)


def load_players(
    file_path: str,
) -> dict[str, dict[str, str]]:
    """Load NFL player metadata."""

    players = {}

    with open(
        file_path,
        "r",
        encoding="utf-8",
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            players[row["player"]] = {
                "position": row["position"],
                "team": row["team"],
            }

    return players


def main():
    """Start the ESPN Fantasy Draft Assistant."""

    # Load NFL players.
    players = load_players(
        PLAYERS
    )

    player_names = list(
        players.keys()
    )

    # Initialize backend pieces.
    screen_reader = ScreenReader()

    player_matcher = PlayerMatcher(
        player_names
    )

    draft_state = DraftState()

    recommender = Recommender(
        RANKINGS,
        urgency_threshold=5,
    )

    # Initialize GUI.
    app = DraftGUI(
        screen_reader=screen_reader,
        player_matcher=player_matcher,
        draft_state=draft_state,
        recommender=recommender,
        players=players,
    )

    app.run()


if __name__ == "__main__":
    main()