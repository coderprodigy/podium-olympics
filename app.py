import pandas as pd
import plotly.express as px
import streamlit as st

import helper
import preprocessor

st.set_page_config(page_title="Podium", page_icon="🏅", layout="wide")

GOLD, SILVER, BRONZE, TEAL = "#FFC94A", "#C9D3E0", "#D98B52", "#35D6C5"


@st.cache_data
def load():
    athletes = pd.read_csv("athlete_events.csv")
    regions = pd.read_csv("noc_regions.csv")
    return preprocessor.preprocess(athletes, regions)


def show(fig, height=420):
    if fig.data[0].type == "heatmap":
        fig.update_xaxes(type="category", tickangle=-90)
    fig.update_layout(
        height=height,
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend_title_text="",
    )
    st.plotly_chart(fig, width="stretch")


def index_from_one(table):
    table.index = range(1, len(table) + 1)
    return table


df = load()

st.sidebar.title("🏅 Podium")
st.sidebar.caption("120 years of the Summer Olympics. Russia includes the Soviet Union, and Germany includes East and West.")
page = st.sidebar.radio("Explore", ["Medal table", "The big picture", "One country"])

if page == "Medal table":
    years, countries = helper.country_year_list(df)
    year = st.sidebar.selectbox("Year", years)
    country = st.sidebar.selectbox("Country", countries)

    if country == "Overall":
        st.title("All time medal table" if year == "Overall" else f"Medal table, {year}")
    else:
        st.title(f"{country}, every Games" if year == "Overall" else f"{country} in {year}")

    tally = helper.fetch_medal_tally(df, year, country)
    if tally.empty:
        st.info("No medals here. Try another year or country.")
    else:
        x = "Year" if "Year" in tally else "region"
        top = tally if x == "Year" else tally.head(12)
        fig = px.bar(
            top.astype({x: str}), x=x, y=helper.MEDALS,
            color_discrete_sequence=[GOLD, SILVER, BRONZE],
            labels={"value": "Medals", "region": ""},
        )
        show(fig)
        st.dataframe(
            index_from_one(tally.rename(columns={"region": "Country"}).astype({x if x == "Year" else "Country": str})),
            width="stretch",
        )

elif page == "The big picture":
    st.title("120 years in numbers")
    # 1906 is in the data, but the IOC does not count it as an official Games.
    official = df[df["Year"] != 1906]
    stats = {
        "Games": official["Year"].nunique(),
        "Host cities": official["City"].nunique(),
        "Sports": df["Sport"].nunique(),
        "Events": df["Event"].nunique(),
        "Countries": df["region"].nunique(),
        "Athletes": df["ID"].nunique(),
    }
    for col, (label, value) in zip(st.columns(6), stats.items()):
        col.metric(label, f"{value:,}")

    st.subheader("Men and women at each Games")
    show(px.area(
        helper.men_vs_women(df), x="Year", y=["Men", "Women"],
        color_discrete_sequence=["#5B8CFF", TEAL], labels={"value": "Athletes"},
    ))

    left, right = st.columns(2)
    with left:
        st.subheader("Countries taking part")
        show(px.line(helper.data_over_time(df, "region"), x="Year", y="Count",
                     color_discrete_sequence=[TEAL]), 320)
    with right:
        st.subheader("Events on the programme")
        show(px.line(helper.data_over_time(df, "Event"), x="Year", y="Count",
                     color_discrete_sequence=[GOLD]), 320)

    st.subheader("When each sport came and went")
    show(px.imshow(helper.events_heatmap(df), aspect="auto",
                   color_continuous_scale=["#0F1626", "#1B6F78", TEAL, "#FFF1B8"],
                   labels=dict(color="Events")), 1100)

    st.subheader("Most decorated athletes")
    sport = st.selectbox("Sport", ["Overall"] + sorted(df["Sport"].unique()))
    st.dataframe(index_from_one(helper.most_successful(df, sport)), width="stretch")

else:
    # Only list countries that have won something.
    winners = sorted(df.dropna(subset=["Medal"])["region"].dropna().unique())
    country = st.sidebar.selectbox("Country", winners, index=winners.index("India"))
    st.title(country)

    st.subheader("Medals at each Games")
    show(px.bar(helper.yearwise_medal_tally(df, country), x="Year", y="Medal",
                color_discrete_sequence=[GOLD], labels={"Medal": "Medals"}), 320)

    st.subheader("Where the medals come from")
    grid = helper.country_event_heatmap(df, country)
    show(px.imshow(grid, aspect="auto",
                   color_continuous_scale=["#0F1626", "#1B6F78", TEAL, "#FFF1B8"],
                   labels=dict(color="Medals")), 180 + 24 * len(grid))

    st.subheader("Best athletes")
    st.dataframe(
        index_from_one(helper.most_successful(df, country=country, top=10).drop(columns="Country")),
        width="stretch",
    )
