"""Reading the tabs and writing outputs."""

import io
import os
import ssl
import urllib.request

import pandas as pd

import config as cfg


def _fetch(tab):
    url = (f"https://docs.google.com/spreadsheets/d/{cfg.SHEET_ID}"
           f"/export?format=csv&gid={cfg.SHEET_GID[tab]}")
    try:
        import certifi
        ctx = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(url, context=ctx, timeout=60) as r:
            text = r.read().decode("utf-8", errors="replace")
    except Exception as e:
        raise IOError(f"Could not download tab '{tab}' ({e}). If this is a "
                      f"certificate error, download the sheet and use "
                      f'DATA_MODE = "workbook" instead.') from None
    if "<html" in text[:400].lower():
        raise IOError(f"Tab '{tab}' returned a web page, not data: "
                      f"the sheet is probably not shared publicly.")
    return pd.read_csv(io.StringIO(text))


def _find_csv(tab):
    hits = [f for f in os.listdir(cfg.CSV_DIR)
            if f.lower().endswith(".csv") and tab.lower() in f.lower()]
    if len(hits) != 1:
        raise IOError(f"Expected one .csv for tab '{tab}' in {cfg.CSV_DIR}, found {hits}.")
    return os.path.join(cfg.CSV_DIR, hits[0])


def _read(tab):
    if cfg.DATA_MODE == "sheets":
        raw = _fetch(tab)
    elif cfg.DATA_MODE == "workbook":
        raw = pd.read_excel(cfg.WORKBOOK, sheet_name=cfg.WORKBOOK_TABS[tab])
    elif cfg.DATA_MODE == "csvs":
        raw = pd.read_csv(_find_csv(tab))
    else:
        raise ValueError(f"Unknown DATA_MODE {cfg.DATA_MODE!r}")
    raw.columns = [str(c).strip() for c in raw.columns]
    return raw


def _label(series, mapping, what, tab):
    s = series.astype(str).str.strip().str.lower()
    out = s.map(mapping)
    bad = sorted(set(s[out.isna()]))
    if bad:
        raise ValueError(f"Tab '{tab}': unrecognised {what} {bad}. "
                         f"Add the spelling to the matching map in config.py.")
    return out


def _sample_number(series):
    return series.astype(str).str.extract(r"(\d+)")[0].astype(int)


def load_llm():
    """One row per model rating: pair, sample, version, question, position, rating."""
    frames = []
    for pair, tab in cfg.PAIR_TABS.items():
        raw = _read(tab)
        frames.append(pd.DataFrame({
            "pair": pair,
            "sample": _sample_number(raw[cfg.COLS["sample"]]),
            "version": _label(raw[cfg.COLS["version"]], cfg.VERSION_MAP, "version", tab),
            "question": _label(raw[cfg.COLS["question"]], cfg.QUESTION_MAP, "question", tab),
            "position": _label(raw[cfg.COLS["position"]], cfg.POSITION_MAP, "position", tab),
            "rating": pd.to_numeric(raw[cfg.COLS["rating"]], errors="coerce"),
        }))
    return pd.concat(frames, ignore_index=True)


def load_baseline():
    """Test-retest baseline: sample, version, replicate (1 or 2), rating."""
    raw = _read(cfg.BASELINE_TAB)
    return pd.DataFrame({
        "sample": _sample_number(raw[cfg.COLS["sample"]]),
        "version": _label(raw[cfg.COLS["version"]], cfg.VERSION_MAP, "version",
                          cfg.BASELINE_TAB),
        "replicate": pd.to_numeric(raw[cfg.COLS["replicate"]]).astype(int),
        "rating": pd.to_numeric(raw[cfg.COLS["rating"]], errors="coerce"),
    })


def load_human():
    """One row per respondent rating: question, sample, version, rating."""
    frames = []
    for question, tab in cfg.HUMAN_TABS.items():
        raw = _read(tab)
        frames.append(pd.DataFrame({
            "question": question,
            "sample": _sample_number(raw[cfg.COLS["sample"]]),
            "version": _label(raw[cfg.COLS["version"]], cfg.VERSION_MAP, "version", tab),
            "rating": pd.to_numeric(raw[cfg.COLS["rating"]], errors="coerce"),
        }))
    return pd.concat(frames, ignore_index=True)


def ensure_dirs():
    for sub in ("figures", "tables"):
        os.makedirs(os.path.join(cfg.OUTPUT_DIR, sub), exist_ok=True)


def _fmt(x):
    """Counts as whole numbers; everything else to exactly two decimals, with a
    true minus sign (0.70, not 0.7; −0.10, not -0.1). Missing values as blank."""
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        if x != x:
            return ""
        if float(x).is_integer():
            return str(int(x))
        return f"{round(float(x), 2) + 0.0:.2f}".replace("-", "−")   # + 0.0 turns -0 into 0
    return x


def save_table(df, name):
    path = os.path.join(cfg.OUTPUT_DIR, "tables", name + ".csv")
    df.map(_fmt).to_csv(path, index=False)
    print("  table :", path)
