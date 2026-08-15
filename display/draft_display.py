"""Terminal display utilities for the ESPN Fantasy Draft Assistant."""

import os

from draft_state import DraftState
from recommender import Recommender


YELLOW = "\033[93m"
RESET = "\033[0m"


def highlight_player_line(
    line: str,
    should_highlight: bool,
) -> str:
    """Highlight urgent recommendations in yellow."""

    if should_highlight:
        return f"{YELLOW}{line}{RESET}"

    return line


def print_recommendation_tables(
    recommender: Recommender,
    draft_state: DraftState,
    num_players: int = 5,
) -> None:
    """Print updated recommendations separated by position."""

    # Clear terminal for live-dashboard behavior.
    os.system("cls")

    # The next overall pick.
    current_pick = (
        draft_state.get_recorded_pick_count() + 1
    )

    recommendations = recommender.get_recommendations_by_position(
        drafted_players=draft_state.get_drafted_players(),
        current_pick=current_pick,
        num_players=num_players,
    )

    print("ESPN Fantasy Draft Assistant")
    print("=" * 85)

    print(
        f"Recorded Picks: "
        f"{draft_state.get_recorded_pick_count()}/"
        f"{draft_state.get_expected_total_picks()}"
    )

    print(f"Current Overall Pick: {current_pick}")

    print(
        f"\n{YELLOW}YELLOW{RESET} = "
        f"player has fallen at least "
        f"{recommender.urgency_threshold:g} picks past ADP"
    )

    print("\nMy Roster:")

    roster = draft_state.get_my_roster()

    if not roster:
        print("No players drafted yet.")

    else:
        for player in roster:

            if player["position"] == "D/ST":
                print(
                    f"- {player['player']} "
                    f"({player['position']})"
                )

            else:
                print(
                    f"- {player['player']} "
                    f"({player['position']}, "
                    f"{player['team']})"
                )

    print("\n" + "=" * 85)
    print("AVAILABLE PLAYER RECOMMENDATIONS")
    print("=" * 85)

    for position, players in recommendations.items():

        print(f"\n{position}")
        print("-" * 85)

        print(
            f"{'Player':<25}"
            f"{'Team':<7}"
            f"{'VBD':<8}"
            f"{'Pos Rank':<10}"
            f"{'ADP':<8}"
            f"{'Urgency':<10}"
        )

        print("-" * 85)

        for player in players:

            adp = player["adp"]

            if adp is None:
                adp_display = "N/A"
            else:
                adp_display = f"{adp:.1f}"

            urgency = player["adp_urgency"]

            if urgency is None:
                urgency_display = "N/A"

            elif urgency > 0:
                urgency_display = f"+{urgency:.1f}"

            else:
                urgency_display = f"{urgency:.1f}"

            line = (
                f"{player['player']:<25}"
                f"{player['team']:<7}"
                f"{player['vbd']:<8.1f}"
                f"{player['position_rank']:<10}"
                f"{adp_display:<8}"
                f"{urgency_display:<10}"
            )

            print(
                highlight_player_line(
                    line=line,
                    should_highlight=player["highlight_urgency"],
                )
            )

    print("\nPress Ctrl+C to stop.")