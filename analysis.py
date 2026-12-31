"""Run the analysis and open the dashboard unless --no-browser is supplied."""
from pathlib import Path
import json
import sys
import webbrowser
import pandas as pd

root = Path(__file__).resolve().parent

def folder(n):
    path = root / f"Task_{n}"
    path.mkdir(exist_ok=True)
    return path

def save(frame, task, name):
    frame.to_csv(folder(task) / f"{name}.csv", index=False, encoding="utf-8-sig")

# Task 1. Import as text to preserve IDs and titles that look like dates.
raw = pd.read_csv(root / "Dataset.csv", dtype=str, keep_default_na=False)
df = raw.apply(lambda col: col.str.strip())
missing = df.apply(lambda col: col.str.lower().isin(["", "not given"]))
audit = pd.DataFrame({"field": df.columns, "missing_before": missing.sum().values,
                      "trimmed": raw.ne(df).sum().values})
print(audit.to_string(index=False))

df = df.mask(missing, "Unknown")

# Preserve country spelling and normalize spacing, type labels and ratings.
df["country"] = df.country.str.replace(r"\s+", " ", regex=True)
df["type"] = df.type.str.lower().map({"movie":"Movie", "tv show":"TV Show"})
df["rating"] = df.rating.str.upper().replace("UNKNOWN","Unknown")
df["date_added"] = pd.to_datetime(df.date_added, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
df["release_year"] = pd.to_numeric(df.release_year)
assert df.show_id.is_unique and not df.isna().any().any()

# Retain the first row only when all nine descriptive fields agree.
fields = df.columns.drop("show_id").tolist()
duplicate = df.duplicated(fields)
removed = df[duplicate].copy()
removed["kept_id"] = df.groupby(fields, sort=False).show_id.transform("first")[duplicate]
save(removed, 1, "duplicate_log")
df = df[~duplicate].copy()
audit["unknown_after"] = missing.loc[df.index].sum().values
save(audit, 1, "quality_checks")
assert df.shape == (8786, 10) and df.show_id.is_unique
assert not df.duplicated(fields).any()
save(df, 1, "netflix_clean")
print(f"Task 1 | {len(raw)} input rows, {duplicate.sum()} duplicates, {len(df)} retained")

# Task 2. Reload the exported file and calculate shares of all titles.
data = pd.read_csv(folder(1) / "netflix_clean.csv")
pd.testing.assert_frame_equal(data, df.reset_index(drop=True), check_dtype=False)
mix = data.type.value_counts().rename_axis("type").reset_index(name="titles")
mix["percent"] = (100 * mix.titles / len(data)).round(2)
save(mix, 2, "content_mix")
print(mix.to_string(index=False))

# Task 3. Count a title once per credited country. Exclude missing labels.
def split_labels(column):
    items = data[["show_id","type",column]].copy()
    items[column] = items[column].str.split(",")
    items = items.explode(column)
    items[column] = items[column].str.strip()
    return items.drop_duplicates(["show_id", column]).reset_index(drop=True)

def counts(frame, column):
    table = pd.crosstab(frame[column], frame.type)
    table["Total"] = table.sum(axis=1)
    return table.sort_values("Total", ascending=False, kind="stable")

countries = split_labels("country")
geo = counts(countries[countries.country != "Unknown"], "country")
geo["rank"] = geo.Total.rank(method="min", ascending=False).astype(int)
save(geo.reset_index(), 3, "country_rankings")
print(geo.head(10))

# Task 4. Include zero-count years. Growth from a zero base is undefined.
annual = counts(data, "release_year").reindex(
    range(data.release_year.min(), data.release_year.max()+1), fill_value=0)
annual["change"] = annual.Total.diff()
previous = annual.Total.shift()
annual["growth_pct"] = (100 * annual.change / previous.where(previous > 0)).round(2)
save(annual.reset_index(), 4, "release_trends")
print(annual.tail(10))

# Task 5. Ratings are exclusive. Genres can overlap.
ratings = counts(data, "rating")
genres = counts(split_labels("listed_in"), "listed_in")
for name, table in [("ratings", ratings), ("genres", genres)]:
    out = table.copy()
    for col in ["Movie","TV Show"]:
        out[col+" pct"] = (100 * table[col] / data.type.eq(col).sum()).round(2)
    save(out.reset_index(), 5, name)

print(ratings.head(), genres.head(), sep="\n")

# Task 6. Compare durations in their original units and validate totals.
data["length"] = data.duration.str.extract(r"^(\d+)")[0].astype(int)
summary = data.groupby("type").length.describe()
summary["unit"] = ["minutes" if t=="Movie" else "seasons" for t in summary.index]
save(summary.round(2).reset_index(), 6, "duration_summary")
assert mix.titles.sum() == annual.Total.sum() == ratings.Total.sum() == len(data)
assert geo.Total.sum() == data.country.ne("Unknown").sum()
assert not data.duplicated(fields).any()
data["added_year"] = pd.to_datetime(data.date_added).dt.year
added = counts(data, "added_year").sort_index()
save(added.reset_index(), 6, "catalog_additions")
assert added.Total.sum() == len(data)
print(summary, added.tail(6), sep="\n")
print("Movies under 90 minutes", ((data.type == "Movie") & (data.length < 90)).sum())
print("Single-season shows", data.duration.eq("1 Season").sum())

# Bundle the aggregate counts for offline use. The narrative describes this snapshot.
tables = {name: {str(k): [int(v.Movie),int(v["TV Show"])] for k,v in table.iterrows()}
          for name,table in [("added",added),("countries",geo),("years",annual),("ratings",ratings),("genres",genres)]}
template = (root / "template.html").read_text(encoding="utf8")
report = root / "report.html"
report.write_text(template.replace("DATA_HERE",json.dumps(tables)),encoding="utf8")
print(f"Dashboard saved to {report}")

if __name__ == "__main__" and "--no-browser" not in sys.argv:
    try:
        if not webbrowser.open(report.as_uri(), new=2):
            print("Could not launch the browser. Open report.html manually.")
    except (OSError, webbrowser.Error) as error:
        print(f"Could not launch the browser ({error}). Open report.html manually.")


