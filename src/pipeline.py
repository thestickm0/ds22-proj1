from pathlib import Path

import pandas as pd

import time


def extract(input_path):
    """Reads the penguin CSV file and return it as a DataFrame."""
    return pd.read_csv(input_path)

def clean(df):
    """Remove rows with missing body mass, drop duplicates, and fix data types.

    Returns the cleaned DataFrame and the number of rows rejected for missing mass.
    """
    rows_before = len(df)
    df = df.dropna(subset=["body_mass_g"])           # only mass matters; NA sex is fine
    rejected = rows_before - len(df)

    df = df.drop_duplicates()
    df = df.astype({"body_mass_g": int})             # float -> int now that NaN is gone
    df = df.assign(body_mass_kg=df["body_mass_g"] / 1000)
    return df, rejected


def summarize(df):
    """Count penguins and average body mass (kg) by species and island."""
    summary = (
        df.groupby(["species", "island"], as_index=False)
        .agg(count=("body_mass_kg", "size"), avg_mass_kg=("body_mass_kg", "mean"))
    )
    summary["avg_mass_kg"] = summary["avg_mass_kg"].round(2)
    return summary


def transform(df):
    """Run cleaning and summarizing. Returns (summary DataFrame, rejected count)."""
    cleaned, rejected = clean(df)
    return summarize(cleaned), rejected

def load(summary, output_path):
    """Write the summary to CSV, creating the output folder if needed."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(output_path, index=False)
    return output_path


def main(input_path="data/penguins_sample.csv",
         output_path="output/penguin_summary.csv"):
    """Run the full pipeline and print run metrics."""
    start = time.perf_counter()

    raw = extract(input_path)
    summary, rejected = transform(raw)
    saved = load(summary, output_path)

    elapsed = time.perf_counter() - start
    print(f"Records read:     {len(raw)}")
    print(f"Records rejected: {rejected}")
    print(f"Rows written:     {len(summary)}")
    print(f"Elapsed time:     {elapsed:.3f} s")
    print(f"Output saved to:  {saved}")


if __name__ == "__main__":
    main()