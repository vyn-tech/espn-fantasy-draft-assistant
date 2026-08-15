"""Tkinter UI for the ESPN Fantasy Draft Assistant."""

import queue
import threading
import tkinter as tk
from tkinter import ttk

from draft_state import DraftState
from recommender import Recommender
from screen_reader import ScreenReader
from utils.player_matcher import PlayerMatcher

from config import DISPLAY_NUM_PLAYERS


class DraftGUI:
    """Main desktop UI for the fantasy draft assistant."""

    def __init__(
        self,
        screen_reader: ScreenReader,
        player_matcher: PlayerMatcher,
        draft_state: DraftState,
        recommender: Recommender,
        players: dict[str, dict[str, str]],
    ):
        self.root = tk.Tk()
        self.root.title("ESPN Fantasy Draft Assistant")
        self.root.geometry("1200x850")

        # -----------------------------
        # Theme colors
        # -----------------------------

        self.background = "#111827"
        self.panel = "#1F2937"
        self.panel_alt = "#273449"

        self.text = "#F9FAFB"
        self.muted_text = "#9CA3AF"

        self.accent = "#D32F2F"
        self.accent_hover = "#EF4444"

        self.urgent_background = "#FACC15"
        self.urgent_text = "#111827"

        # -----------------------------
        # Backend pieces
        # -----------------------------

        self.screen_reader = screen_reader
        self.player_matcher = player_matcher
        self.draft_state = draft_state
        self.recommender = recommender
        self.players = players

        self.draft_started = False
        self.tables = {}

        # -----------------------------
        # Background worker
        # -----------------------------

        # Worker sends detected players back to Tkinter through this queue.
        self.result_queue = queue.Queue()

        # Prevent multiple OCR workers from running at the same time.
        self.worker_running = False

        # Tkinter styling.
        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.configure_styles()
        self.build_layout()

        # Populate draft positions based on default team count.
        self.update_draft_positions()

        # Show initial empty state.
        self.refresh_display()

    def configure_styles(self):
        """Configure the visual theme of the application."""

        self.root.configure(
            bg=self.background
        )

        # -----------------------------
        # Frames
        # -----------------------------

        self.style.configure(
            "TFrame",
            background=self.background,
        )

        self.style.configure(
            "TLabelframe",
            background=self.background,
            foreground=self.text,
            bordercolor="#374151",
            relief="solid",
        )

        self.style.configure(
            "TLabelframe.Label",
            background=self.background,
            foreground=self.text,
            font=(
                "Segoe UI",
                11,
                "bold",
            ),
        )

        # -----------------------------
        # Labels
        # -----------------------------

        self.style.configure(
            "TLabel",
            background=self.background,
            foreground=self.text,
            font=(
                "Segoe UI",
                10,
            ),
        )

        self.style.configure(
            "Status.TLabel",
            background=self.background,
            foreground=self.text,
            font=(
                "Segoe UI",
                12,
                "bold",
            ),
        )

        self.style.configure(
            "Waiting.TLabel",
            background=self.background,
            foreground=self.muted_text,
            font=(
                "Segoe UI",
                10,
                "bold",
            ),
        )

        self.style.configure(
            "Monitoring.TLabel",
            background=self.background,
            foreground="#22C55E",
            font=(
                "Segoe UI",
                10,
                "bold",
            ),
        )

        # -----------------------------
        # Buttons
        # -----------------------------

        self.style.configure(
            "Accent.TButton",
            background=self.accent,
            foreground=self.text,
            borderwidth=0,
            padding=8,
            font=(
                "Segoe UI",
                10,
                "bold",
            ),
        )

        self.style.map(
            "Accent.TButton",
            background=[
                (
                    "active",
                    self.accent_hover,
                ),
                (
                    "disabled",
                    "#4B5563",
                ),
            ],
            foreground=[
                (
                    "disabled",
                    "#D1D5DB",
                ),
            ],
        )

        # -----------------------------
        # Comboboxes
        # -----------------------------

        self.style.configure(
            "TCombobox",
            fieldbackground=self.panel,
            background=self.panel,
            foreground=self.text,
            arrowcolor=self.text,
            bordercolor="#4B5563",
            lightcolor=self.panel,
            darkcolor=self.panel,
        )

        self.style.map(
            "TCombobox",
            fieldbackground=[
                (
                    "readonly",
                    self.panel,
                ),
                (
                    "disabled",
                    "#374151",
                ),
            ],
            foreground=[
                (
                    "readonly",
                    self.text,
                ),
                (
                    "disabled",
                    "#9CA3AF",
                ),
            ],
        )

        # -----------------------------
        # Recommendation tables
        # -----------------------------

        self.style.configure(
            "Treeview",
            background=self.panel,
            fieldbackground=self.panel,
            foreground=self.text,
            borderwidth=0,
            rowheight=28,
            font=(
                "Segoe UI",
                10,
            ),
        )

        self.style.configure(
            "Treeview.Heading",
            background=self.panel_alt,
            foreground=self.text,
            borderwidth=0,
            relief="flat",
            font=(
                "Segoe UI",
                10,
                "bold",
            ),
        )

        self.style.map(
            "Treeview",
            background=[
                (
                    "selected",
                    self.accent,
                ),
            ],
            foreground=[
                (
                    "selected",
                    self.text,
                ),
            ],
        )

        self.style.map(
            "Treeview.Heading",
            background=[
                (
                    "active",
                    "#374151",
                ),
            ],
        )

        # -----------------------------
        # Scrollbars
        # -----------------------------

        self.style.configure(
            "Vertical.TScrollbar",
            background=self.panel_alt,
            troughcolor=self.background,
            bordercolor=self.background,
            arrowcolor=self.text,
        )

    def build_layout(self):
        """Create the main UI layout."""

        setup_frame = ttk.LabelFrame(
            self.root,
            text="Draft Setup",
        )

        setup_frame.pack(
            fill="x",
            padx=15,
            pady=10,
        )

        ttk.Label(
            setup_frame,
            text="Teams:",
        ).grid(
            row=0,
            column=0,
            padx=5,
            pady=8,
        )

        self.num_teams_var = tk.IntVar(
            value=10
        )

        self.num_teams_box = ttk.Combobox(
            setup_frame,
            textvariable=self.num_teams_var,
            values=[
                8,
                10,
                12,
                14,
            ],
            width=5,
            state="readonly",
        )

        self.num_teams_box.grid(
            row=0,
            column=1,
            padx=5,
            pady=8,
        )

        self.num_teams_box.bind(
            "<<ComboboxSelected>>",
            self.update_draft_positions,
        )

        ttk.Label(
            setup_frame,
            text="Draft Position:",
        ).grid(
            row=0,
            column=2,
            padx=5,
            pady=8,
        )

        self.draft_position_var = tk.IntVar(
            value=1
        )

        self.draft_position_box = ttk.Combobox(
            setup_frame,
            textvariable=self.draft_position_var,
            width=5,
            state="readonly",
        )

        self.draft_position_box.grid(
            row=0,
            column=3,
            padx=5,
            pady=8,
        )

        ttk.Label(
            setup_frame,
            text="Rounds:",
        ).grid(
            row=0,
            column=4,
            padx=5,
            pady=8,
        )

        self.num_rounds_var = tk.IntVar(
            value=16
        )

        self.num_rounds_box = ttk.Combobox(
            setup_frame,
            textvariable=self.num_rounds_var,
            values=[
                14,
                15,
                16,
                17,
                18,
            ],
            width=5,
            state="readonly",
        )

        self.num_rounds_box.grid(
            row=0,
            column=5,
            padx=5,
            pady=8,
        )

        ttk.Label(
            setup_frame,
            text="Draft Type:",
        ).grid(
            row=0,
            column=6,
            padx=5,
            pady=8,
        )

        self.draft_type_var = tk.StringVar(
            value="snake"
        )

        self.draft_type_box = ttk.Combobox(
            setup_frame,
            textvariable=self.draft_type_var,
            values=[
                "snake",
            ],
            width=8,
            state="readonly",
        )

        self.draft_type_box.grid(
            row=0,
            column=7,
            padx=5,
            pady=8,
        )

        ttk.Label(
            setup_frame,
            text="Display Players:",
        ).grid(
            row=0,
            column=8,
            padx=5,
            pady=8,
        )

        self.display_num_players_var = tk.IntVar(
            value=DISPLAY_NUM_PLAYERS
        )

        self.display_num_players_box = ttk.Combobox(
            setup_frame,
            textvariable=self.display_num_players_var,
            values=[
                3,
                5,
                7,
                10,
            ],
            width=5,
            state="readonly",
        )

        self.display_num_players_box.grid(
            row=0,
            column=9,
            padx=5,
            pady=8,
        )

        self.start_button = ttk.Button(
            setup_frame,
            text="START DRAFT",
            command=self.start_draft,
            style="Accent.TButton",
        )

        self.start_button.grid(
            row=0,
            column=10,
            padx=15,
            pady=8,
        )

        self.monitoring_label = ttk.Label(
            setup_frame,
            text="● Waiting",
            style="Waiting.TLabel",
        )

        self.monitoring_label.grid(
            row=0,
            column=11,
            padx=10,
            pady=8,
        )

        # -----------------------------
        # Draft status
        # -----------------------------

        status_frame = ttk.Frame(
            self.root
        )

        status_frame.pack(
            fill="x",
            padx=15,
            pady=(5, 10),
        )

        self.current_pick_label = ttk.Label(
            status_frame,
            text="Current Pick: 1",
            style="Status.TLabel",
        )

        self.current_pick_label.pack(
            side="left",
            padx=10,
        )

        self.recorded_label = ttk.Label(
            status_frame,
            text="Recorded: 0 / 160",
            style="Status.TLabel",
        )

        self.recorded_label.pack(
            side="left",
            padx=20,
        )

        self.latest_pick_label = ttk.Label(
            status_frame,
            text="Latest Pick: None",
            style="Status.TLabel",
        )

        self.latest_pick_label.pack(
            side="right",
            padx=10,
        )

        # -----------------------------
        # My roster
        # -----------------------------

        roster_frame = ttk.LabelFrame(
            self.root,
            text="My Roster",
        )

        roster_frame.pack(
            fill="x",
            padx=15,
            pady=10,
        )

        self.roster_list = tk.Listbox(
            roster_frame,
            height=5,
            bg=self.panel,
            fg=self.text,
            selectbackground=self.accent,
            selectforeground=self.text,
            borderwidth=0,
            highlightthickness=0,
            relief="flat",
            font=(
                "Segoe UI",
                10,
            ),
        )

        self.roster_list.pack(
            fill="x",
            padx=10,
            pady=10,
        )

        # -----------------------------
        # Recommendation tables
        # -----------------------------

        recommendations_frame = ttk.Frame(
            self.root
        )

        recommendations_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10,
        )

        recommendations_frame.columnconfigure(
            0,
            weight=1,
        )

        recommendations_frame.columnconfigure(
            1,
            weight=1,
        )

        recommendations_frame.rowconfigure(
            0,
            weight=1,
        )

        recommendations_frame.rowconfigure(
            1,
            weight=1,
        )

        positions = [
            ("QB", 0, 0),
            ("RB", 0, 1),
            ("WR", 1, 0),
            ("TE", 1, 1),
        ]

        for position, row, column in positions:
            self.create_position_table(
                recommendations_frame,
                position,
                row,
                column,
            )

    def create_position_table(
        self,
        parent,
        position: str,
        row: int,
        column: int,
    ):
        """Create a recommendation table for one position."""

        frame = ttk.LabelFrame(
            parent,
            text=position,
        )

        frame.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=6,
            pady=6,
        )

        columns = (
            "player",
            "team",
            "vbd",
            "adp",
            "urgency",
        )

        tree = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            height=5,
        )

        tree.heading("player", text="Player")
        tree.heading("team", text="Team")
        tree.heading("vbd", text="VBD")
        tree.heading("adp", text="ADP")
        tree.heading("urgency", text="Urgency")

        tree.column(
            "player",
            width=170,
        )

        tree.column(
            "team",
            width=55,
            anchor="center",
        )

        tree.column(
            "vbd",
            width=55,
            anchor="center",
        )

        tree.column(
            "adp",
            width=55,
            anchor="center",
        )

        tree.column(
            "urgency",
            width=70,
            anchor="center",
        )

        tree.tag_configure(
            "urgent",
            background=self.urgent_background,
            foreground=self.urgent_text,
        )

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=tree.yview,
        )

        tree.configure(
            yscrollcommand=scrollbar.set
        )

        tree.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(8, 0),
            pady=8,
        )

        scrollbar.pack(
            side="right",
            fill="y",
            padx=(0, 8),
            pady=8,
        )

        self.tables[position] = tree

    def update_draft_positions(
        self,
        event=None,
    ):
        """Update draft positions based on number of teams."""

        num_teams = self.num_teams_var.get()

        self.draft_position_box["values"] = list(
            range(1, num_teams + 1)
        )

        if self.draft_position_var.get() > num_teams:
            self.draft_position_var.set(1)

    def update_status(self):
        """Update current draft status."""

        recorded_picks = (
            self.draft_state.get_recorded_pick_count()
        )

        total_picks = (
            self.draft_state.get_expected_total_picks()
        )

        current_pick = min(
            recorded_picks + 1,
            total_picks,
        )

        self.current_pick_label.config(
            text=f"Current Pick: {current_pick}"
        )

        self.recorded_label.config(
            text=(
                f"Recorded: "
                f"{recorded_picks} / {total_picks}"
            )
        )

    def update_roster(self):
        """Update the user's fantasy roster."""

        self.roster_list.delete(
            0,
            tk.END,
        )

        roster = self.draft_state.get_my_roster()

        if not roster:

            self.roster_list.insert(
                tk.END,
                "No players drafted yet.",
            )

            return

        for player in roster:

            if player["position"] == "D/ST":

                display = (
                    f"{player['player']} "
                    f"({player['position']})"
                )

            else:

                display = (
                    f"{player['player']} "
                    f"({player['position']}, "
                    f"{player['team']})"
                )

            self.roster_list.insert(
                tk.END,
                display,
            )

    def update_recommendations(self):
        """Update all recommendation tables."""

        current_pick = min(
            self.draft_state.get_recorded_pick_count() + 1,
            self.draft_state.get_expected_total_picks(),
        )

        display_num_players = (
            self.display_num_players_var.get()
        )

        recommendations = (
            self.recommender.get_recommendations_by_position(
                drafted_players=(
                    self.draft_state.get_drafted_players()
                ),
                current_pick=current_pick,
                num_players=display_num_players,
            )
        )

        for position, players in recommendations.items():

            tree = self.tables[position]

            for row in tree.get_children():
                tree.delete(row)

            for player in players:

                adp = player.get(
                    "adp"
                )

                urgency = player.get(
                    "adp_urgency"
                )

                if adp is None:
                    adp_display = "N/A"

                else:
                    adp_display = (
                        f"{adp:.1f}"
                    )

                if urgency is None:
                    urgency_display = "N/A"

                elif urgency > 0:
                    urgency_display = (
                        f"+{urgency:.1f}"
                    )

                else:
                    urgency_display = (
                        f"{urgency:.1f}"
                    )

                tags = ()

                if player.get(
                    "highlight_urgency",
                    False,
                ):
                    tags = (
                        "urgent",
                    )

                tree.insert(
                    "",
                    tk.END,
                    values=(
                        player["player"],
                        player["team"],
                        f"{player['vbd']:.1f}",
                        adp_display,
                        urgency_display,
                    ),
                    tags=tags,
                )

    def refresh_display(self):
        """Refresh all GUI information."""

        self.update_status()
        self.update_roster()
        self.update_recommendations()

    # =========================================================
    # BACKGROUND DRAFT DETECTION
    # =========================================================

    def detect_pick_worker(self):
        """Run screenshot capture, OCR, and matching off the UI thread."""

        try:

            # Capture ESPN.
            screenshot_path = (
                self.screen_reader.capture_screen()
            )

            # Run OCR.
            ocr_results = (
                self.screen_reader.extract_text(
                    screenshot_path
                )
            )

            if not ocr_results:
                return

            player_text = (
                ocr_results[0]
            )

            # Match OCR text to player.
            player, confidence = (
                self.player_matcher.match_player(
                    player_text
                )
            )

            if (
                player is None
                or confidence < 70
            ):
                return

            # Determine position/team.
            if player.endswith(
                "D/ST"
            ):

                position = "D/ST"
                team = None

            else:

                player_data = (
                    self.players.get(
                        player,
                        {},
                    )
                )

                position = (
                    player_data.get(
                        "position",
                        "UNKNOWN",
                    )
                )

                team = (
                    player_data.get(
                        "team",
                        "UNKNOWN",
                    )
                )

            # Send result back to the Tkinter thread.
            self.result_queue.put(
                {
                    "player": player,
                    "confidence": confidence,
                    "position": position,
                    "team": team,
                }
            )

        finally:

            # Allow another OCR worker to start.
            self.worker_running = False

    def process_worker_results(self):
        """Handle worker results on the main Tkinter thread."""

        while not self.result_queue.empty():

            result = (
                self.result_queue.get()
            )

            player = result["player"]
            position = result["position"]
            team = result["team"]

            was_added = (
                self.draft_state.add_drafted_player(
                    player,
                    position,
                    team,
                )
            )

            if was_added:

                self.latest_pick_label.config(
                    text=(
                        f"Latest Pick: "
                        f"{player}"
                    )
                )

                self.refresh_display()

    def check_draft(self):
        """Schedule background draft detection without freezing Tkinter."""

        if not self.draft_started:
            return

        # Start a worker only if one is not
        # currently performing OCR.
        if not self.worker_running:

            self.worker_running = True

            worker = threading.Thread(
                target=self.detect_pick_worker,
                daemon=True,
            )

            worker.start()

        # Process anything returned by the worker.
        self.process_worker_results()

        # Check again shortly.
        self.root.after(
            100,
            self.check_draft,
        )

    def start_draft(self):
        """Apply draft settings and begin monitoring."""

        if self.draft_started:
            return

        num_teams = (
            self.num_teams_var.get()
        )

        draft_position = (
            self.draft_position_var.get()
        )

        num_rounds = (
            self.num_rounds_var.get()
        )

        draft_type = (
            self.draft_type_var.get()
        )

        if draft_position > num_teams:
            return

        # Apply settings.
        self.draft_state.num_teams = (
            num_teams
        )

        self.draft_state.num_rounds = (
            num_rounds
        )

        self.draft_state.draft_position = (
            draft_position
        )

        self.draft_state.draft_type = (
            draft_type
        )

        self.draft_started = True

        # Disable setup controls.
        self.num_teams_box.config(
            state="disabled"
        )

        self.draft_position_box.config(
            state="disabled"
        )

        self.num_rounds_box.config(
            state="disabled"
        )

        self.draft_type_box.config(
            state="disabled"
        )

        self.display_num_players_box.config(
            state="disabled"
        )

        self.start_button.config(
            state="disabled"
        )

        self.monitoring_label.config(
            text="● Monitoring",
            style="Monitoring.TLabel",
        )

        self.refresh_display()

        # Start live monitoring.
        self.root.after(
            100,
            self.check_draft,
        )

    def run(self):
        """Start the GUI."""

        self.root.mainloop()