# ESPN Fantasy Draft Assistant

A desktop fantasy football draft assistant that monitors an ESPN Fantasy Football draft in real time and recommends available players using **Value Based Drafting (VBD)** and **Average Draft Position (ADP)**.

The assistant uses screen capture and OCR to detect drafted players, tracks the state of the draft, and displays live recommendations through a Tkinter GUI.

## Features

- Real-time ESPN draft monitoring
- Automatic player detection using OCR
- Fuzzy player-name matching
- Tracks all drafted players
- Automatically tracks your fantasy roster
- VBD-based player recommendations
- ADP urgency detection
- Highlights players who have fallen significantly past their ADP
- Separate recommendation tables for:
  - QB
  - RB
  - WR
  - TE
- Configurable league size
- Configurable draft position
- Configurable number of rounds
- Configurable number of displayed recommendations
- Snake draft support
- Desktop GUI built with Tkinter

## How Recommendations Work

### VBD

**Value Based Drafting (VBD)** is the primary ranking metric pulled from FantasyPros.

Players with higher VBD are prioritized because they provide more value relative to replacement-level players at their position.

### ADP Urgency

ADP is used as a timing signal rather than as part of the player's ranking.

Urgency is calculated as:

```text
Urgency = Current Pick - ADP
```

For example:

```text
Current Pick: 45
Player ADP:   37

Urgency = +8
```

A positive value means the player has fallen past their expected draft position.

Players whose urgency exceeds the configured threshold are highlighted in the GUI.

## Project Structure

```text
ESPN-Fantasy-Draft-Assistant/
│
├── main.py
├── config.py
├── draft_state.py
├── recommender.py
├── screen_reader.py
│
├── data/
│   ├── players.csv
│   └── rankings.csv
│
├── ui/
│   ├── __init__.py
│   └── draft_gui.py
│
├── utils/
│   ├── __init__.py
│   ├── player_loader.py
│   ├── player_matcher.py
│   └── ranking_cleaner.py
│
├── screen_shots/
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements

- Python 3.10+
- Windows recommended
- ESPN Fantasy Football draft
- Python packages listed in `requirements.txt`

Major libraries used include:

- EasyOCR
- OpenCV
- MSS
- RapidFuzz
- Tkinter

## Installation

### 1. Clone the repository

```bash
git clone <YOUR-GITHUB-REPOSITORY-URL>
```

Move into the project directory:

```bash
cd ESPN-Fantasy-Draft-Assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

On Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

EasyOCR may download model files the first time the application is run.

## Configuration

Before starting a draft, make sure the screen capture settings in `config.py` match the computer and monitor being used.

Screen capture settings may include values such as:

```python
MONITOR_NUMBER = 2

SCREEN_LEFT = ...
SCREEN_TOP = ...
SCREEN_WIDTH = ...
SCREEN_HEIGHT = ...
```

The capture region should contain the ESPN interface area where the latest drafted player appears.

Different monitors, resolutions, browser sizes, or display scaling settings may require these values to be adjusted.

## Running the Application

Make sure the virtual environment is activated:

```bash
.venv\Scripts\activate
```

Then run:

```bash
python main.py
```

The desktop interface will open.

Before starting the draft, select:

- Number of teams
- Your draft position
- Number of rounds
- Number of recommendations to display

Then click **Start Draft**.

## Draft Monitoring

Once the draft starts, the application repeatedly:

1. Captures the configured ESPN screen region.
2. Processes the screenshot with OpenCV.
3. Uses EasyOCR to read the latest drafted player.
4. Uses fuzzy matching to match the OCR result to an NFL player.
5. Adds newly detected players to the draft state.
6. Determines whether the selection belongs to your roster.
7. Removes drafted players from the available-player pool.
8. Recalculates ADP urgency.
9. Updates the recommendation tables.

## Recommendation Display

Recommendations are separated into four positional groups:

```text
QB
RB
WR
TE
```

Each recommendation displays information such as:

```text
Player | Team | VBD | ADP | Urgency
```

Players are ordered primarily by **VBD**.

ADP does not directly change the VBD ranking. Instead, it indicates how urgently a player should be considered based on where they are normally drafted.

### Urgency Highlighting

Players who have fallen far enough beyond their ADP are highlighted in yellow.

This helps distinguish between:

- **Who is most valuable?** → VBD
- **Who may need to be drafted now?** → ADP urgency

## Data

`data/players.csv`

Contains player names, teams, and positions used for player matching and draft tracking.

`data/rankings.csv`

Contains cleaned FantasyPros ranking data used by the recommender, including fields such as:

```text
rank
player
team
position
position_rank
vbd
vorp
vols
adp
vs_adp
```

## Current Limitations

- Screen capture coordinates may need to be recalibrated on different computers.
- OCR accuracy depends on ESPN's UI, screen resolution, and browser scaling.
- Incorrect OCR results can occasionally cause player-matching errors.
- The application currently relies on the ESPN draft interface remaining visually consistent.
- Recommendations currently focus on VBD and ADP urgency rather than full roster-construction optimization.

## Future Improvements

Potential additions include:

- Automatic screen-region calibration
- Improved OCR validation
- Roster construction recommendations
- Positional need weighting
- Bye-week awareness
- Detection of positional runs
- Estimating whether a player will survive until the user's next pick
- Draft history / pick log
- Undo or manually correct an incorrectly detected pick
- Additional league settings
- Improved GUI customization
- Packaging the application as a standalone executable

## Disclaimer

This project is an independent fantasy football tool and is not affiliated with or endorsed by ESPN or FantasyPros.