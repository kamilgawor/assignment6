'''
Generally manipulates raw data such that it satisfies minimum quality conditions. Complete data processing can be done after performing EDA.

'''

import pandas as pd 
from argparse import ArgumentParser
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT_DIR / "data" / "raw" / "nyc_trees_2015.csv"
OUT_PATH = ROOT_DIR / "data" / "prepared" / "data.parquet"

KEEP_COLS = [
    "tree_id", "block_id", "created_at", "tree_dbh", "stump_diam",
    "curb_loc", "health", "spc_latin", "steward", "guards",
    "sidewalk", "user_type", "root_stone", "root_grate", "root_other",
    "trunk_wire", "trnk_light", "trnk_other", "brch_light", "brch_shoe",
    "brch_other", "community board", "borough", "cncldist",
]

parser = ArgumentParser()
parser.add_argument("borough", nargs="*", choices=["manhattan", "bronx", "brooklyn", "queens", "staten-island", "all"],
                    default=["all"], type=str.lower)

args = parser.parse_args()


def main():

    """1. Load data from path:"""
    df = pd.read_csv(RAW_PATH, low_memory=False)
    n_raw = len(df)

    """2. 'tree_id' is a primary key - drop all records missing this value.
    'health' is our target variable - drop all records missing this value."""
    df = df.dropna(subset=["tree_id", "health"])

    """3. Ensure PK uniqenuess."""
    df = df.drop_duplicates(subset="tree_id")

    """4. Choose trees that are alive."""
    df = df[df["status"] == "Alive"].copy()

    """5. Lowercase all string columns."""
    strings = df.select_dtypes(include=["string", "object"]).columns
    df[strings] = df[strings].map(lambda x: x.lower() if isinstance(x, str) else x)

    """6. Choose relevant subset based on districts."""
    target_dist = ["all"]
    if "all" not in args.borough:
        target_dist = [d.replace("-", " ") for d in args.borough]
        df = df[df["borough"].isin(target_dist)].copy()

    

    """7. Select columns that we are interested in."""
    data = df[KEEP_COLS].copy()

    """8. Save prepared data."""
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    data.to_parquet(OUT_PATH, index=False)

    print("Data preparation was successful.")
    print(f"Selected boroughs: {target_dist}")
    print(f"Raw rows: {n_raw:,}   |   Ready rows: {len(data):,}")
    print(f"Dataset saved to -> {OUT_PATH}")


if __name__ == "__main__":
    main()