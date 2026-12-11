"""Automated tests for the penguin ETL pipeline."""

import numpy as np
import pandas as pd

from src.pipeline import clean, extract, load, main, summarize

SAMPLE = "data/penguins_sample.csv"
EXPECTED = "data/expected_summary.csv"


def test_extract():
    """The 11-row sample loads with all 8 original columns."""
    df = extract(SAMPLE)
    assert len(df) == 11
    assert list(df.columns) == [
        "species", "island", "bill_length_mm", "bill_depth_mm",
        "flipper_length_mm", "body_mass_g", "sex", "year",
    ]
    assert df.loc[0, "body_mass_g"] == 3750


def test_clean():
    """Two identical rows become one; 3750 g becomes 3.75 kg; grams become integers."""
    df = pd.DataFrame({
        "species": ["Adelie", "Adelie", "Gentoo"],
        "island": ["Torgersen", "Torgersen", "Biscoe"],
        "body_mass_g": [3750.0, 3750.0, 5500.0],
    })
    cleaned, rejected = clean(df)
    assert len(cleaned) == 2
    assert rejected == 0
    assert pd.api.types.is_integer_dtype(cleaned["body_mass_g"])
    assert cleaned["body_mass_kg"].tolist() == [3.75, 5.5]


def test_summarize():
    """Masses 3.0 and 4.0 kg in one group average to 3.5 with count 2."""
    df = pd.DataFrame({
        "species": ["Adelie", "Adelie"],
        "island": ["Dream", "Dream"],
        "body_mass_kg": [3.0, 4.0],
    })
    summary = summarize(df)
    assert summary.loc[0, "count"] == 2
    assert summary.loc[0, "avg_mass_kg"] == 3.5


def test_missing_data():
    """A row with NaN mass is rejected and counted; a row with NaN sex stays."""
    df = pd.DataFrame({
        "species": ["Adelie", "Adelie", "Adelie"],
        "island": ["Torgersen", "Torgersen", "Torgersen"],
        "body_mass_g": [3750.0, np.nan, 3475.0],
        "sex": ["male", np.nan, np.nan],
    })
    cleaned, rejected = clean(df)
    assert rejected == 1
    assert len(cleaned) == 2
    assert cleaned["body_mass_g"].tolist() == [3750, 3475]


def test_load(tmp_path):
    """The saved CSV has the summary columns and the same values, no index column."""
    summary = pd.DataFrame({
        "species": ["Gentoo"], "island": ["Biscoe"],
        "count": [2], "avg_mass_kg": [5.04],
    })
    out_file = load(summary, tmp_path / "out" / "summary.csv")
    saved = pd.read_csv(out_file)
    assert list(saved.columns) == ["species", "island", "count", "avg_mass_kg"]
    assert saved.loc[0, "avg_mass_kg"] == 5.04


def test_full(tmp_path):
    """Running extract -> transform -> load on the sample reproduces expected_summary.csv."""
    out_file = tmp_path / "penguin_summary.csv"
    main(SAMPLE, out_file)
    actual = pd.read_csv(out_file)
    expected = pd.read_csv(EXPECTED)
    pd.testing.assert_frame_equal(actual, expected)