MEDALS = ["Gold", "Silver", "Bronze"]

# A relay team wins one medal, not four. These columns identify one team medal.
TEAM_MEDAL = ["Team", "NOC", "Games", "Year", "City", "Sport", "Event", "Medal"]


def country_year_list(df):
    years = ["Overall"] + sorted(df["Year"].unique().tolist())
    countries = ["Overall"] + sorted(df["region"].dropna().unique().tolist())
    return years, countries


def fetch_medal_tally(df, year, country):
    medals = df.drop_duplicates(subset=TEAM_MEDAL)
    if year != "Overall":
        medals = medals[medals["Year"] == int(year)]
    if country != "Overall":
        medals = medals[medals["region"] == country]

    if year == "Overall" and country != "Overall":
        tally = medals.groupby("Year")[MEDALS].sum().reset_index()
    else:
        tally = (
            medals.groupby("region")[MEDALS]
            .sum()
            .sort_values(MEDALS, ascending=False)
            .reset_index()
        )
    tally["Total"] = tally[MEDALS].sum(axis=1)
    return tally[tally["Total"] > 0].reset_index(drop=True)


def data_over_time(df, col):
    """How many different values of `col` appear at each Games."""
    return df.groupby("Year")[col].nunique().reset_index(name="Count")


def by_year(table, df):
    """One evenly spaced column for each Games, including the ones with nothing."""
    table = table.reindex(columns=sorted(df["Year"].unique())).fillna(0)
    table.columns = table.columns.astype(str)
    return table


def events_heatmap(df):
    events = df.drop_duplicates(["Year", "Sport", "Event"])
    return by_year(events.pivot_table(
        index="Sport", columns="Year", values="Event", aggfunc="count"
    ), df)


def most_successful(df, sport="Overall", country=None, top=15):
    won = df.dropna(subset=["Medal"])
    if sport != "Overall":
        won = won[won["Sport"] == sport]
    if country:
        won = won[won["region"] == country]
    # Group by ID, because two athletes can share a name.
    table = won.groupby("ID").agg(
        Athlete=("Name", "first"),
        Country=("region", "first"),
        Sport=("Sport", "first"),
        Gold=("Gold", "sum"),
        Silver=("Silver", "sum"),
        Bronze=("Bronze", "sum"),
    )
    table["Medals"] = table[MEDALS].sum(axis=1)
    return (
        table.sort_values(["Medals"] + MEDALS, ascending=False)
        .head(top)
        .reset_index(drop=True)
    )


def yearwise_medal_tally(df, country):
    won = df.dropna(subset=["Medal"]).drop_duplicates(subset=TEAM_MEDAL)
    return won[won["region"] == country].groupby("Year")["Medal"].count().reset_index()


def country_event_heatmap(df, country):
    won = df.dropna(subset=["Medal"]).drop_duplicates(subset=TEAM_MEDAL)
    won = won[won["region"] == country]
    return by_year(won.pivot_table(
        index="Sport", columns="Year", values="Medal", aggfunc="count"
    ), df)


def men_vs_women(df):
    counts = df.groupby(["Year", "Sex"])["ID"].nunique().unstack(fill_value=0)
    return counts.rename(columns={"M": "Men", "F": "Women"}).reset_index()
