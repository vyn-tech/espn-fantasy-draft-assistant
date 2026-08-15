"""Recommendation logic for the ESPN Fantasy Draft Assistant."""

import csv


class Recommender:
    """Recommend available players using VBD, with optional ADP awareness."""

    def __init__(
        self,
        rankings_file: str,
        urgency_threshold: float = 5.0,
    ):
        self.rankings = self.load_rankings(rankings_file)
        self.urgency_threshold = urgency_threshold

    def load_rankings(self, file_path: str) -> list[dict]:
        """Load cleaned VBD rankings from CSV."""

        rankings = []

        with open(file_path, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                adp_value = (row.get("adp") or "").strip()
                vbd_value = (row.get("vbd") or "").strip()

                rankings.append(
                    {
                        "rank": int(row["rank"]),
                        "player": row["player"],
                        "team": row["team"],
                        "position": row["position"],
                        "position_rank": int(row["position_rank"]),
                        "vbd": float(vbd_value) if vbd_value else 0.0,
                        "vorp": float(row["vorp"]) if row["vorp"] else 0.0,
                        "vols": float(row["vols"]) if row["vols"] else 0.0,
                        "adp": float(adp_value) if adp_value else None,
                        "vs_adp": row["vs_adp"],
                    }
                )

        return rankings

    def get_available_players(
        self,
        drafted_players: list[str],
    ) -> list[dict]:
        """Return ranked players who have not already been drafted."""

        drafted_set = set(drafted_players)

        return [
            player
            for player in self.rankings
            if player["player"] not in drafted_set
        ]

    def calculate_adp_urgency(
        self,
        player: dict,
        current_pick: int,
    ) -> float | None:
        """Return how far the current pick is past or before a player's ADP.

        Positive:
            Player has fallen past ADP.

        Zero:
            Current pick is approximately the player's ADP.

        Negative:
            Player normally gets drafted later.
        """

        if player["adp"] is None:
            return None

        return current_pick - player["adp"]

    def is_urgent_pick(
        self,
        urgency: float | None,
    ) -> bool:
        """Return True if a player's urgency meets the threshold."""

        if urgency is None:
            return False

        return urgency >= self.urgency_threshold

    def get_players_by_position(
        self,
        drafted_players: list[str],
        position: str,
        current_pick: int,
        num_players: int = 5,
    ) -> list[dict]:
        """Return best available players at a specific position."""

        available_players = self.get_available_players(
            drafted_players
        )

        position_players = [
            player.copy()
            for player in available_players
            if player["position"] == position
        ]

        for player in position_players:
            # VBD is the main ranking score.
            player["recommendation_score"] = player["vbd"]

            # ADP is a separate timing / urgency signal.
            player["adp_urgency"] = self.calculate_adp_urgency(
                player,
                current_pick,
            )

            # Flag players whose urgency meets the threshold.
            player["highlight_urgency"] = self.is_urgent_pick(
                player["adp_urgency"]
            )

        # Higher VBD is better.
        position_players.sort(
            key=lambda player: player["recommendation_score"],
            reverse=True,
        )

        return position_players[:num_players]

    def get_recommendations_by_position(
        self,
        drafted_players: list[str],
        current_pick: int,
        num_players: int = 5,
    ) -> dict[str, list[dict]]:
        """Return recommendation lists separated by position."""

        positions = [
            "QB",
            "RB",
            "WR",
            "TE",
        ]

        recommendations = {}

        for position in positions:
            recommendations[position] = (
                self.get_players_by_position(
                    drafted_players=drafted_players,
                    position=position,
                    current_pick=current_pick,
                    num_players=num_players,
                )
            )

        return recommendations


if __name__ == "__main__":
    recommender = Recommender(
        "data/rankings.csv",
        urgency_threshold=5,
    )

    drafted = [
        "Jahmyr Gibbs",
        "Bijan Robinson",
        "Puka Nacua",
    ]

    current_pick = 10

    recommendations = (
        recommender.get_recommendations_by_position(
            drafted_players=drafted,
            current_pick=current_pick,
            num_players=5,
        )
    )

    for position, players in recommendations.items():

        print(f"\n{position}")
        print("-" * 100)

        for player in players:

            adp_display = (
                f"{player['adp']:.1f}"
                if player["adp"] is not None
                else "N/A"
            )

            urgency = player["adp_urgency"]

            if urgency is None:
                urgency_display = "N/A"

            elif urgency > 0:
                urgency_display = f"+{urgency:.1f}"

            else:
                urgency_display = f"{urgency:.1f}"

            urgent_display = (
                "YES"
                if player["highlight_urgency"]
                else "NO"
            )

            print(
                f"{player['player']:<25}"
                f"VBD: {player['vbd']:<6.1f}"
                f"ADP: {adp_display:<8}"
                f"Urgency: {urgency_display:<8}"
                f"Highlight: {urgent_display}"
            )