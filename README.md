<img src="assets/banner.svg" width="100%" alt="Podium. 120 years of the Olympics, ready to explore.">

Every Summer Games from Athens 1896 to Rio 2016 in one app. Pick a year, pick a country and see who won what.

![The all time medal table in Podium](assets/medals.png)

### Three things you'll find in here

* 🏊 Michael Phelps has 28 medals. The next best athlete has 18.
* 🚀 No women competed in 1896. In Rio there were 5,034.
* 🏑 India won a hockey medal at every Games from 1928 to 1972.

### Explore

**Medal table** compares countries at one Games or across all of them.<br>
**The big picture** shows how the Games grew, which sports came and went, and the most decorated athletes.<br>
**One country** shows where a country's medals come from, sport by sport.

![The big picture page in Podium](assets/big-picture.png)

### Run it

```bash
git clone https://github.com/coderprodigy/podium-olympics
cd podium-olympics
pip install -r requirements.txt
streamlit run app.py
```

### How it works

The data has 271,116 rows, one for each athlete in each event. That makes counting medals harder than it looks. A relay team of four shows up as four gold medals, so Podium counts one medal per team. It also tracks athletes by ID, because two people can share a name.

`preprocessor.py` cleans the data, `helper.py` does the counting and `app.py` draws the pages.

**Built with** Python, pandas, Plotly and Streamlit.<br>
**Data** from [120 years of Olympic history](https://www.kaggle.com/datasets/heesoo37/120-years-of-olympic-history-athletes-and-results) on Kaggle.

I first built this in 2021 and refreshed it in 2026. More of my work is at [dilreetsingh.netlify.app](https://dilreetsingh.netlify.app).
