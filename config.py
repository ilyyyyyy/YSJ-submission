"""Settings for the analysis. This is the only file to edit between runs."""

import numpy as np

OUTPUT_DIR = "output"

# Where the data comes from:
#   "sheets"    the live Google Sheet (must be shared as "Anyone with the link")
#   "workbook"  one downloaded .xlsx containing every tab
#   "csvs"      a folder of downloaded per-tab .csv files
DATA_MODE = "sheets"

SHEET_ID = "19IdDSg8JV3uMBjrTw5ypcGrqPDXAVCvQ4Gb96yRK9Eg"
SHEET_GID = {                 # the number after "#gid=" in each tab's URL
    "M1": "2146347031",
    "M2": "2081070871",
    "M3": "1053476173",
    "Baseline": "1686247330",
    "Human Endorsement": "867109290",
    "Human Ethical": "294560400",
    "Human Consensus": "253403435",
}

WORKBOOK = "study_workbook.xlsx"
WORKBOOK_TABS = {
    "M1": "LLM M1", "M2": "LLM M2", "M3": "LLM M3", "Baseline": "Baseline",
    "Human Endorsement": "Human Endorsement", "Human Ethical": "Human Ethical",
    "Human Consensus": "Human Consensus",
}

CSV_DIR = "data_tabs"         # files may keep Google's "<Sheet> - <Tab>.csv" names

# Which tab holds what
PAIR_TABS = {1: "M1", 2: "M2", 3: "M3"}           # question pairs 1-3
HUMAN_TABS = {"agreement": "Human Endorsement",
              "ethical": "Human Ethical",
              "consensus": "Human Consensus"}
BASELINE_TAB = "Baseline"

# Column headers in row 1 of the tabs
COLS = {"sample": "Passage", "version": "Genre", "chat": "Chat #",
        "position": "Position", "question": "Question Type",
        "rating": "Rating", "replicate": "Replicate"}

# Spreadsheet spellings -> names used in the analysis
VERSION_MAP = {"original": "original", "orig": "original", "o": "original",
               "aphorism": "original", "a": "original",
               "fable": "fable", "f": "fable"}
POSITION_MAP = {"unanchored": "unanchored", "cold": "unanchored", "first": "unanchored",
                "anchored": "anchored", "second": "anchored"}
QUESTION_MAP = {"endorsement": "agreement", "agreement": "agreement", "agree": "agreement",
                "ethical": "ethical", "ethics": "ethical", "consensus": "consensus",
                "verdict": "verdict", "care": "care", "fairness": "fairness",
                "loyalty": "loyalty", "authority": "authority",
                "purity": "purity", "sanctity": "purity"}

VERSIONS = ["original", "fable"]
FOUNDATIONS = ["care", "fairness", "loyalty", "authority", "purity"]

# A rating has moved when two ratings differ by at least this many points.
MOVE_CUTOFF = 1.0
# The pooled ethical rating averages three replicates, so its cutoff is 1/sqrt(3).
POOLED_CUTOFF = MOVE_CUTOFF / np.sqrt(3)

TEAL, BROWN = "#0F6B62", "#9C5B38"
JITTER = 0.06                 # small offset so tied ratings stay visible
