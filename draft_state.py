"""Tracks the current state of the fantasy draft."""

from config import (
    NUM_TEAMS,
    NUM_ROUNDS,
    DRAFT_POSITION,
    DRAFT_TYPE,
)


class DraftState:
    def __init__(
        self,
        num_teams: int = 10,
        num_rounds: int = 16,
        draft_position: int = 1,
        draft_type: str = "snake",
    ):
        self.num_teams = num_teams
        self.num_rounds = num_rounds
        self.draft_position = draft_position
        self.draft_type = draft_type

        self.drafted_players: list[str] = []
        self.my_roster: list[dict[str, str]] = []

    def add_drafted_player(
        self,
        player: str,
        position: str | None = None,
        team: str | None = None,
    ) -> bool:
        """Add a player to the draft and track my roster if it is my pick."""

        if self.is_drafted(player):
            return False

        self.drafted_players.append(player)

        # Overall pick number is how many picks have been recorded.
        current_pick = len(self.drafted_players)

        # If this pick belongs to me, add the player to my roster.
        if current_pick in self.get_all_my_picks():
            self.my_roster.append(
                {
                    "player": player,
                    "position": position or "UNKNOWN",
                    "team": team or "UNKNOWN",
                }
            )

        return True

    def is_drafted(self, player: str) -> bool:
        """Check whether a player has already been drafted."""
        return player in self.drafted_players

    def get_my_roster(self) -> list[dict[str, str]]:
        """Return my current fantasy roster."""
        return self.my_roster

    def get_position_counts(self) -> dict[str, int]:
        """Return the number of players drafted at each position."""

        counts: dict[str, int] = {}

        for player in self.my_roster:
            position = player["position"]

            counts[position] = counts.get(position, 0) + 1

        return counts

    def get_drafted_players(self) -> list[str]:
        """Return all drafted players."""
        return self.drafted_players

    def get_expected_total_picks(self) -> int:
        """Return the expected number of picks in the draft."""
        return self.num_teams * self.num_rounds

    def get_recorded_pick_count(self) -> int:
        """Return the number of picks recorded so far."""
        return len(self.drafted_players)

    def get_remaining_pick_count(self) -> int:
        """Return the number of picks remaining."""
        return (
            self.get_expected_total_picks()
            - self.get_recorded_pick_count()
        )

    def get_my_pick_in_round(self, round_number: int) -> int:
        """Return my pick number within a given round."""

        if self.draft_type != "snake":
            return self.draft_position

        # Odd rounds go in normal order.
        if round_number % 2 == 1:
            return self.draft_position

        # Even rounds reverse the order.
        return self.num_teams - self.draft_position + 1

    def get_my_overall_pick(self, round_number: int) -> int:
        """Return my overall pick number for a given round."""

        pick_in_round = self.get_my_pick_in_round(round_number)

        return (
            (round_number - 1) * self.num_teams
            + pick_in_round
        )

    def get_all_my_picks(self) -> list[int]:
        """Return all of my overall picks in the draft."""

        return [
            self.get_my_overall_pick(round_number)
            for round_number in range(1, self.num_rounds + 1)
        ]


if __name__ == "__main__":
    draft = DraftState()

    # Test enough picks to reach your first pick at overall pick 7.
    draft.add_drafted_player("Player 1", "WR", "PHI")
    draft.add_drafted_player("Player 2", "RB", "DET")
    draft.add_drafted_player("Player 3", "WR", "MIN")
    draft.add_drafted_player("Player 4", "QB", "BUF")
    draft.add_drafted_player("Player 5", "RB", "ATL")
    draft.add_drafted_player("Player 6", "TE", "ARI")

    # This is your pick at overall pick 7.
    draft.add_drafted_player(
        "Omarion Hampton",
        "RB",
        "LAC",
    )

    print("My roster:")
    print(draft.get_my_roster())

    print("\nPosition counts:")
    print(draft.get_position_counts())

    print("\nMy draft picks:")

    for round_number in range(1, draft.num_rounds + 1):
        overall_pick = draft.get_my_overall_pick(round_number)

        print(
            f"Round {round_number}: "
            f"Overall Pick {overall_pick}"
        )