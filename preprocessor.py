import pandas as pd


def preprocess(df, region_df):
    """Keep the Summer Games, add country names and one column per medal."""
    df = df[df["Season"] == "Summer"]
    df = df.merge(region_df, on="NOC", how="left").drop_duplicates()
    return pd.concat([df, pd.get_dummies(df["Medal"], dtype=int)], axis=1)
