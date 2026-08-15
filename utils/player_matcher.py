"""Player matching utilities for the ESPN draft assistant."""

from rapidfuzz import process, fuzz


# ESPN displays defenses using the team nickname only.
DEFENSE_NAMES = [
    "Cardinals D/ST",
    "Falcons D/ST",
    "Ravens D/ST",
    "Bills D/ST",
    "Panthers D/ST",
    "Bears D/ST",
    "Bengals D/ST",
    "Browns D/ST",
    "Cowboys D/ST",
    "Broncos D/ST",
    "Lions D/ST",
    "Packers D/ST",
    "Texans D/ST",
    "Colts D/ST",
    "Jaguars D/ST",
    "Chiefs D/ST",
    "Raiders D/ST",
    "Chargers D/ST",
    "Rams D/ST",
    "Dolphins D/ST",
    "Vikings D/ST",
    "Patriots D/ST",
    "Saints D/ST",
    "Giants D/ST",
    "Jets D/ST",
    "Eagles D/ST",
    "Steelers D/ST",
    "49ers D/ST",
    "Seahawks D/ST",
    "Buccaneers D/ST",
    "Titans D/ST",
    "Commanders D/ST",
]


class PlayerMatcher:
    """Matches OCR text to known NFL players and defenses."""

    def __init__(self, player_names: list[str]):
        """Initialize the matcher with players and NFL defenses."""

        self.player_names = player_names

        # Combine individual players and defenses into one matching pool.
        self.all_names = player_names + DEFENSE_NAMES

    def extract_name(self, text: str) -> str:
        """Extract the player or defense name from ESPN OCR text."""

        # Check whether the OCR text contains a known defense nickname.
        for defense in DEFENSE_NAMES:

            # Get just the team nickname.
            # Example: "Chiefs D/ST" -> "Chiefs"
            team_name = defense.split()[0]

            if team_name.lower() in text.lower():
                return defense

        # Normal player format:
        # "Omarion Hampton / LAC RB"
        if "/" in text:
            text = text.split("/")[0]

        return text.strip()

    def match_player(self, text: str) -> tuple[str | None, float]:
        """Find the closest known player or defense."""

        cleaned_name = self.extract_name(text)

        match = process.extractOne(
            cleaned_name,
            self.all_names,
            scorer=fuzz.ratio,
        )

        if match is None:
            return None, 0.0

        matched_name, score, _ = match

        return matched_name, score


if __name__ == "__main__":
    # Small test player list.
    players = [
        "Omarion Hampton",
        "Ja'Marr Chase",
        "Justin Jefferson",
        "Bijan Robinson",
        "Jahmyr Gibbs",
    ]

    matcher = PlayerMatcher(players)

    # Test normal player OCR.
    player, confidence = matcher.match_player(
        "Omarion Hamptcn / LAC RB"
    )

    print("Player test:")
    print(player)
    print(confidence)

    # Test defense OCR.
    defense, confidence = matcher.match_player(
        "Broncos D/ST"
    )

    print("\nDefense test:")
    print(defense)
    print(confidence)