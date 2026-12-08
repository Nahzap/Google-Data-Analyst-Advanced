"""Publish the Course 2 TLC exploratory charts to local Superset.

Python prepares the trip table and the summaries. Superset draws them.
This dashboard is separate from the distance-and-fare scatter board.
"""

import json
import os
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

BASE = os.environ.get("SUPERSET_URL", "http://127.0.0.1:8088")
ROOT = Path(__file__).resolve().parent
CSV_SRC = Path(os.environ.get(
    "TLC_CSV",
    r"D:\Coursera\Course 2\2017_Yellow_Taxi_Trip_Data.csv",
))
WORK = ROOT / "outputs"
DASHBOARD_TITLE = "NYC TLC: exploratory data analysis"
OPENER = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
VENDORS = {1: "Creative Mobile Technologies", 2: "VeriFone"}
YEAR = pd.date_range("2017-01-01", "2017-12-31", freq="D")


def magnitude_spectrum(daily_values):
    """Amplitude of each frequency in a daily series, excluding the average."""
    values = np.asarray(daily_values, dtype=float)
    values = values - values.mean()
    window = np.hanning(len(values))
    amplitude = 2.0 * np.abs(np.fft.rfft(values * window)) / window.sum()
    frequency_per_day = np.fft.rfftfreq(len(values), d=1.0)
    # Two days is the shortest rhythm a daily series can show. Sixty days is
    # long enough to include a month and still leave the line readable.
    keep = (frequency_per_day >= 1 / 60) & (frequency_per_day <= 0.5)
    cycles_per_week = frequency_per_day[keep] * 7
    return cycles_per_week, amplitude[keep]


def spectrum_note(unit, amount, cycles, magnitude, caution):
    top_at = int(np.argmax(magnitude))
    top = float(magnitude[top_at])
    second = float(np.partition(magnitude, -2)[-2])
    period_days = 7.0 / float(cycles[top_at])
    weekly = abs(period_days - 7) <= 0.5 and top >= 1.35 * second
    reading = (
        "Each point is one frequency. "
        "1 on the horizontal axis means once a week. "
        f"The height is the size of that rise and fall, in {unit}."
    )
    if weekly:
        detail = (
            f" The tall peak is the weekly rhythm, about {amount(top)}. "
            "That is small next to the differences between trips in the chart above."
        )
    else:
        detail = (
            f" No single peak stands out. The tallest bump is about {amount(top)}, "
            f"about every {period_days:.0f} days, and its neighbors are almost as tall."
        )
    return reading + detail + caution


def api(method, path, payload=None, token=None, csrf=None):
    data = None if payload is None else json.dumps(payload).encode()
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if payload is not None:
        headers["Content-Type"] = "application/json"
    if csrf:
        headers["X-CSRFToken"] = csrf
        headers["Referer"] = BASE + "/"
    request = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with OPENER.open(request, timeout=180) as response:
            body = response.read().decode()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as error:
        detail = error.read().decode()
        raise RuntimeError(f"{method} {path} -> {error.code} {detail[:2500]}") from error


def metric(column, label, aggregate="AVG"):
    return {
        "aggregate": aggregate,
        "column": {"column_name": column},
        "expressionType": "SIMPLE",
        "hasCustomLabel": True,
        "label": label,
        "optionName": "metric_" + column + "_" + aggregate.lower(),
        "sqlExpression": None,
    }


def load_frame(frame, table, column_sql):
    if frame.isna().any().any():
        raise SystemExit(f"{table} has nulls\n{frame.isna().sum()}")
    csv_path = WORK / f"_{table}.csv"
    frame.to_csv(csv_path, index=False)
    subprocess.run(["docker", "cp", str(csv_path), f"superset_db:/tmp/{table}.csv"], check=True)
    subprocess.run(["docker", "exec", "superset_db", "chmod", "644", f"/tmp/{table}.csv"], check=True)
    sql = f"""
DROP TABLE IF EXISTS public.{table};
CREATE TABLE public.{table} ({column_sql});
\\copy public.{table} FROM '/tmp/{table}.csv' WITH (FORMAT csv, HEADER true)
GRANT SELECT ON public.{table} TO examples;
"""
    subprocess.run(
        ["docker", "exec", "-i", "superset_db", "psql", "-U", "superset", "-d", "examples", "-v", "ON_ERROR_STOP=1"],
        input=sql.encode(),
        check=True,
    )
    print("loaded", table, len(frame))


def prepare():
    raw = pd.read_csv(CSV_SRC)
    pickup = pd.to_datetime(raw["tpep_pickup_datetime"])
    dropoff = pd.to_datetime(raw["tpep_dropoff_datetime"])
    trips = pd.DataFrame({
        "trip_id": range(1, len(raw) + 1),
        "population": "All trips",
        "trip_distance": raw["trip_distance"].astype(float),
        "total_amount": raw["total_amount"].astype(float),
        "tip_amount": raw["tip_amount"].astype(float),
        "duration_min": (dropoff - pickup).dt.total_seconds() / 60,
        "vendor": raw["VendorID"].map(VENDORS),
        "passenger_count": raw["passenger_count"].astype(int),
        "month_num": pickup.dt.month.astype(int),
        "day_num": pickup.dt.dayofweek.astype(int) + 1,
        "dropoff_id": raw["DOLocationID"].astype(int),
    })
    trips["month_label"] = trips["month_num"].map(lambda n: f"{n:02d} · {MONTHS[n - 1]}")
    trips["day_label"] = trips["day_num"].map(lambda n: f"{n} · {DAYS[n - 1]}")
    trips["passenger_label"] = trips["passenger_count"].map(lambda n: f"{n} passengers")
    trips["pickup"] = pickup

    by_month = (
        trips.groupby(["month_num", "month_label"], as_index=False)
        .agg(rides=("trip_id", "size"), revenue=("total_amount", "sum"))
        .sort_values("month_num")
    )
    by_day = (
        trips.groupby(["day_num", "day_label"], as_index=False)
        .agg(rides=("trip_id", "size"), revenue=("total_amount", "sum"))
        .sort_values("day_num")
    )
    by_passenger = (
        trips.groupby(["passenger_count", "passenger_label"], as_index=False)
        .agg(mean_tip=("tip_amount", "mean"), trips=("trip_id", "size"))
        .sort_values("passenger_count")
    )
    by_dropoff = (
        trips.groupby("dropoff_id", as_index=False)
        .agg(mean_distance=("trip_distance", "mean"), rides=("trip_id", "size"))
    )
    by_dropoff["dropoff_label"] = by_dropoff["dropoff_id"].map(lambda n: f"{n:03d}")
    by_distance = by_dropoff.sort_values(["mean_distance", "dropoff_id"])
    by_distance["distance_order"] = [f"{i:03d} · Zone {zone}" for i, zone in enumerate(by_distance["dropoff_id"], start=1)]
    by_dropoff = by_dropoff.merge(by_distance[["dropoff_id", "distance_order"]], on="dropoff_id")

    spectrum_specs = [
        ("duration", "duration_min", None, "minutes", "{:.2f}".format,
         " A few rides last many hours, and one extreme trip is enough to make this line jagged."),
        ("duration_60", "duration_min", trips["duration_min"] <= 60, "minutes", "{:.2f}".format, ""),
        ("distance", "trip_distance", None, "miles", "{:.2f}".format, ""),
        ("distance_10", "trip_distance", trips["trip_distance"] <= 10, "miles", "{:.2f}".format, ""),
        ("total", "total_amount", None, "dollars", lambda value: f"${value:.2f}",
         " The charge of $1,200.29 is one spike, and a spike spreads across many frequencies."),
        ("tip", "tip_amount", None, "dollars", lambda value: f"${value:.2f}", ""),
    ]
    spectrum_frames = []
    spectrum_notes = {}
    for key, column, mask, unit, amount, caution in spectrum_specs:
        chosen = trips if mask is None else trips.loc[mask]
        daily = chosen.set_index("pickup").resample("D")[column].mean().reindex(YEAR)
        if daily.isna().all():
            raise SystemExit(f"{key} has no daily values")
        daily = daily.fillna(daily.median())
        cycles, magnitude = magnitude_spectrum(daily)
        spectrum_frames.append(pd.DataFrame({
            "series": key,
            "cycles_per_week": cycles,
            "magnitude": magnitude,
        }))
        spectrum_notes[key] = spectrum_note(unit, amount, cycles, magnitude, caution)
        print(key, spectrum_notes[key])
    spectra = pd.concat(spectrum_frames, ignore_index=True)
    spectra["cycles_per_week"] = spectra["cycles_per_week"].round(3)
    spectra["magnitude"] = spectra["magnitude"].round(4)
    if spectra.duplicated(["series", "cycles_per_week"]).any():
        raise SystemExit("rounded frequencies collided")

    load_frame(
        trips[[
            "trip_id", "population", "trip_distance", "total_amount", "tip_amount",
            "duration_min", "vendor", "passenger_count", "month_label", "day_label",
            "passenger_label", "dropoff_id",
        ]],
        "nyc_eda_trips",
        "trip_id integer NOT NULL, population text NOT NULL, trip_distance double precision NOT NULL, "
        "total_amount double precision NOT NULL, tip_amount double precision NOT NULL, "
        "duration_min double precision NOT NULL, vendor text NOT NULL, passenger_count integer NOT NULL, "
        "month_label text NOT NULL, day_label text NOT NULL, passenger_label text NOT NULL, "
        "dropoff_id integer NOT NULL",
    )
    load_frame(
        by_month[["month_label", "rides", "revenue"]],
        "nyc_eda_by_month",
        "month_label text NOT NULL, rides integer NOT NULL, revenue double precision NOT NULL",
    )
    load_frame(
        by_day[["day_label", "rides", "revenue"]],
        "nyc_eda_by_day",
        "day_label text NOT NULL, rides integer NOT NULL, revenue double precision NOT NULL",
    )
    load_frame(
        by_passenger[["passenger_label", "mean_tip", "trips"]],
        "nyc_eda_by_passenger",
        "passenger_label text NOT NULL, mean_tip double precision NOT NULL, trips integer NOT NULL",
    )
    load_frame(
        by_dropoff[["dropoff_label", "distance_order", "mean_distance", "rides"]],
        "nyc_eda_by_dropoff",
        "dropoff_label text NOT NULL, distance_order text NOT NULL, "
        "mean_distance double precision NOT NULL, rides integer NOT NULL",
    )
    load_frame(
        spectra[["series", "cycles_per_week", "magnitude"]],
        "nyc_eda_spectrum",
        "series text NOT NULL, cycles_per_week double precision NOT NULL, "
        "magnitude double precision NOT NULL",
    )
    print("passenger counts")
    print(by_passenger.to_string(index=False))
    return {"spectrum_notes": spectrum_notes}


def main():
    spectrum_notes = prepare()["spectrum_notes"]
    login = api(
        "POST",
        "/api/v1/security/login",
        {"username": "admin", "password": "admin", "provider": "db", "refresh": True},
    )
    token = login["access_token"]
    csrf = api("GET", "/api/v1/security/csrf_token/", token=token)["result"]
    databases = api("GET", "/api/v1/database/?q=(page:0,page_size:20)", token=token)["result"]
    database_id = next(item["id"] for item in databases if item["database_name"] == "examples")
    datasets = api("GET", "/api/v1/dataset/?q=(page:0,page_size:200)", token=token)["result"]
    by_table = {item["table_name"]: item["id"] for item in datasets}

    def ensure_dataset(table_name):
        dataset_id = by_table.get(table_name)
        if dataset_id is None:
            created = api(
                "POST",
                "/api/v1/dataset/",
                {"database": database_id, "schema": "public", "table_name": table_name},
                token=token,
                csrf=csrf,
            )
            dataset_id = created.get("id") or created["result"]["id"]
            print("dataset created", table_name, dataset_id)
            return dataset_id
        api("PUT", f"/api/v1/dataset/{dataset_id}/refresh", token=token, csrf=csrf)
        print("dataset refreshed", table_name, dataset_id)
        return dataset_id

    dataset_ids = {
        name: ensure_dataset(name)
        for name in [
            "nyc_eda_trips",
            "nyc_eda_by_month",
            "nyc_eda_by_day",
            "nyc_eda_by_passenger",
            "nyc_eda_by_dropoff",
            "nyc_eda_spectrum",
        ]
    }
    dashboards = api("GET", "/api/v1/dashboard/?q=(page:0,page_size:100)", token=token)["result"]
    dashboard = next((item for item in dashboards if item["dashboard_title"] == DASHBOARD_TITLE), None)
    if dashboard is None:
        created = api(
            "POST",
            "/api/v1/dashboard/",
            {"dashboard_title": DASHBOARD_TITLE, "published": True},
            token=token,
            csrf=csrf,
        )
        dashboard_id = created.get("id") or created["result"]["id"]
    else:
        dashboard_id = dashboard["id"]

    titles = []

    def bar(dataset_key, x_axis, column, label, y_title, number_format):
        return {
            "viz_type": "echarts_timeseries_bar",
            "datasource": f"{dataset_ids[dataset_key]}__table",
            "x_axis": x_axis,
            "x_axis_sort": x_axis,
            "x_axis_sort_asc": True,
            "metrics": [metric(column, label, "AVG")],
            "groupby": [],
            "adhoc_filters": [],
            "row_limit": 500,
            "show_legend": False,
            "y_axis_format": number_format,
            "x_axis_title": "",
            "y_axis_title": y_title,
            "y_axis_title_margin": 60,
            "xAxisLabelRotation": 35,
            "color_scheme": "supersetColors",
            "orientation": "vertical",
            "rich_tooltip": True,
        }

    def histogram(column, y_title, bins, groupby=None, filters=None):
        return {
            "viz_type": "histogram_v2",
            "datasource": f"{dataset_ids['nyc_eda_trips']}__table",
            "column": column,
            "groupby": groupby or [],
            "adhoc_filters": filters or [],
            "row_limit": 50000,
            "bins": bins,
            "normalize": False,
            "cumulative": False,
            "show_legend": bool(groupby),
            "y_axis_title": y_title,
            "x_axis_title": column.replace("_", " "),
            "color_scheme": "supersetColors",
        }

    def spread(measure, label, y_format=",.2f", filters=None):
        # trip_id is unique, so each trip keeps its own x position.
        return {
            "viz_type": "echarts_timeseries_scatter",
            "datasource": f"{dataset_ids['nyc_eda_trips']}__table",
            "x_axis": "trip_id",
            "x_axis_sort": "trip_id",
            "x_axis_sort_asc": True,
            "metrics": [metric(measure, label, "AVG")],
            "groupby": [],
            "adhoc_filters": filters or [],
            "row_limit": 30000,
            "show_legend": False,
            "markerEnabled": True,
            "markerSize": 3,
            "y_axis_format": y_format,
            "xAxisNumberFormat": ",.0f",
            "x_axis_title": "Trips",
            "y_axis_title": label,
            "y_axis_title_margin": 70,
            "x_axis_title_margin": 36,
            "color_scheme": "supersetColors",
            "rich_tooltip": True,
            "zoomable": True,
        }

    def spectrum(series_key, y_title, y_format):
        return {
            "viz_type": "echarts_timeseries_line",
            "datasource": f"{dataset_ids['nyc_eda_spectrum']}__table",
            "x_axis": "cycles_per_week",
            "x_axis_sort": "cycles_per_week",
            "x_axis_sort_asc": True,
            "metrics": [metric("magnitude", y_title, "AVG")],
            "groupby": [],
            "adhoc_filters": [{
                "clause": "WHERE",
                "expressionType": "SIMPLE",
                "subject": "series",
                "operator": "==",
                "comparator": series_key,
                "operatorId": "EQUALS",
            }],
            "row_limit": 500,
            "show_legend": False,
            "markerEnabled": False,
            "y_axis_format": y_format,
            "xAxisNumberFormat": ",.1f",
            "x_axis_title": "Cycles per week",
            "y_axis_title": y_title,
            "y_axis_title_margin": 70,
            "x_axis_title_margin": 40,
            "color_scheme": "supersetColors",
            "rich_tooltip": True,
        }

    def limit(subject, operator, comparator, operator_id):
        return [{
            "clause": "WHERE",
            "expressionType": "SIMPLE",
            "subject": subject,
            "operator": operator,
            "comparator": comparator,
            "operatorId": operator_id,
        }]

    above_ten = [{
        "clause": "WHERE",
        "expressionType": "SIMPLE",
        "subject": "tip_amount",
        "operator": ">",
        "comparator": 10,
        "operatorId": "GREATER_THAN",
    }]
    specs = [
        ("Ride duration (minutes)", "nyc_eda_trips", "echarts_timeseries_scatter", spread("duration_min", "Duration (minutes)"),
         "Each trip has its own place on the horizontal axis. Most rides are short. One lasts about 24 hours."),
        ("Ride duration spectrum", "nyc_eda_spectrum", "echarts_timeseries_line",
         spectrum("duration", "Magnitude (minutes)", ",.2f"), spectrum_notes["duration"]),
        ("Ride duration up to 60 minutes", "nyc_eda_trips", "echarts_timeseries_scatter",
         spread("duration_min", "Duration (minutes)", filters=limit("duration_min", "<=", 60, "LESS_THAN_OR_EQUAL")),
         "Trips of 60 minutes or less, each in its own position. The center is near 11 minutes."),
        ("Ride duration up to 60 minutes spectrum", "nyc_eda_spectrum", "echarts_timeseries_line",
         spectrum("duration_60", "Magnitude (minutes)", ",.2f"), spectrum_notes["duration_60"]),
        ("Trip distance (miles)", "nyc_eda_trips", "echarts_timeseries_scatter", spread("trip_distance", "Trip distance (miles)"),
         "Each trip has its own place on the horizontal axis. Most trips are short. The longest is 33.96 miles."),
        ("Trip distance spectrum", "nyc_eda_spectrum", "echarts_timeseries_line",
         spectrum("distance", "Magnitude (miles)", ",.2f"), spectrum_notes["distance"]),
        ("Trip distance up to 10 miles", "nyc_eda_trips", "echarts_timeseries_scatter",
         spread("trip_distance", "Trip distance (miles)", filters=limit("trip_distance", "<=", 10, "LESS_THAN_OR_EQUAL")),
         "Trips of 10 miles or less, each in its own position. The center is about 1.6 miles."),
        ("Trip distance up to 10 miles spectrum", "nyc_eda_spectrum", "echarts_timeseries_line",
         spectrum("distance_10", "Magnitude (miles)", ",.2f"), spectrum_notes["distance_10"]),
        ("Trip distance distribution", "nyc_eda_trips", "histogram_v2", histogram("trip_distance", "Trips", 20),
         "Most trips are short. The tall bars are the short rides. The long tail is a small number of much longer trips."),
        ("Total amount ($)", "nyc_eda_trips", "echarts_timeseries_scatter", spread("total_amount", "Total amount ($)", "$,.2f"),
         "Each trip has its own place on the horizontal axis. The typical total is about $12. One charge is $1,200.29."),
        ("Total amount spectrum", "nyc_eda_spectrum", "echarts_timeseries_line",
         spectrum("total", "Magnitude ($)", "$,.2f"), spectrum_notes["total"]),
        ("Total amount distribution", "nyc_eda_trips", "histogram_v2", histogram("total_amount", "Trips", 20),
         "Most totals are small. The shape is piled at the low end, with a thin tail of large charges."),
        ("Tip amount ($)", "nyc_eda_trips", "echarts_timeseries_scatter", spread("tip_amount", "Tip amount ($)", "$,.2f"),
         "Each trip has its own place on the horizontal axis. Card tips only. Cash tips are not in this column. Many trips show a tip of $0."),
        ("Tip amount spectrum", "nyc_eda_spectrum", "echarts_timeseries_line",
         spectrum("tip", "Magnitude ($)", "$,.2f"), spectrum_notes["tip"]),
        ("Tip amount distribution", "nyc_eda_trips", "histogram_v2", histogram("tip_amount", "Trips", 20),
         "The largest bar is the lowest bin, because about 35% of trips have a recorded tip of $0."),
        ("Tips by vendor", "nyc_eda_trips", "histogram_v2", histogram("tip_amount", "Trips", 15, ["vendor"]),
         "Creative Mobile Technologies and VeriFone, named on the legend. The two shapes are similar."),
        ("Tips over $10 by vendor", "nyc_eda_trips", "histogram_v2", histogram("tip_amount", "Trips", 10, ["vendor"], above_ten),
         "Only tips above $10. VeriFone has more of these large tips than Creative Mobile Technologies. The counts are 275 and 171."),
        ("Mean tip by passenger count", "nyc_eda_by_passenger", "echarts_timeseries_bar",
         bar("nyc_eda_by_passenger", "passenger_label", "mean_tip", "Mean tip ($)", "Mean tip ($)", "$,.2f"),
         "Mean card tip for each passenger count the driver entered. The means stay near $1.50 to $1.90. More passengers does not mean a higher tip."),
        ("Rides by month", "nyc_eda_by_month", "echarts_timeseries_bar",
         bar("nyc_eda_by_month", "month_label", "rides", "Rides", "Rides", ",.0f"),
         "Trip counts by pickup month. March is the highest month and July is the lowest. The range is about 1,700 to 2,050."),
        ("Revenue by month", "nyc_eda_by_month", "echarts_timeseries_bar",
         bar("nyc_eda_by_month", "month_label", "revenue", "Total amount ($)", "Total amount ($)", "$,.0f"),
         "Sum of total_amount by pickup month. May is the highest month and July is the lowest."),
        ("Rides by day of week", "nyc_eda_by_day", "echarts_timeseries_bar",
         bar("nyc_eda_by_day", "day_label", "rides", "Rides", "Rides", ",.0f"),
         "Friday has the most rides. Monday and Sunday have the fewest."),
        ("Revenue by day of week", "nyc_eda_by_day", "echarts_timeseries_bar",
         bar("nyc_eda_by_day", "day_label", "revenue", "Total amount ($)", "Total amount ($)", "$,.0f"),
         "Thursday has the highest total charges. Sunday has the lowest."),
        ("Mean trip distance by drop-off zone", "nyc_eda_by_dropoff", "echarts_timeseries_bar",
         bar("nyc_eda_by_dropoff", "distance_order", "mean_distance", "Mean distance (miles)", "Mean distance (miles)", ",.1f"),
         "Zones are ordered from the shortest mean trip to the longest. A few drop-off zones, including 23, 29, and 210, have much longer mean trips."),
        ("Rides by drop-off zone", "nyc_eda_by_dropoff", "echarts_timeseries_bar",
         bar("nyc_eda_by_dropoff", "dropoff_label", "rides", "Rides", "Rides", ",.0f"),
         "Each bar is one TLC zone that appears in the data. Missing zone numbers are omitted, so the bars sit next to each other."),
    ]

    charts = api("GET", "/api/v1/chart/?q=(page:0,page_size:200)", token=token)["result"]
    names = {title for title, _, _, _, _ in specs}
    for item in charts:
        if item["slice_name"] in names:
            api("DELETE", f"/api/v1/chart/{item['id']}", token=token, csrf=csrf)
            print("deleted", item["id"], item["slice_name"])

    created = []
    for title, dataset_key, viz_type, params, description in specs:
        titles.append(title)
        result = api(
            "POST",
            "/api/v1/chart/",
            {
                "slice_name": title,
                "description": description,
                "viz_type": viz_type,
                "datasource_id": dataset_ids[dataset_key],
                "datasource_type": "table",
                "params": json.dumps(params),
                "dashboards": [dashboard_id],
            },
            token=token,
            csrf=csrf,
        )
        chart_id = result.get("id") or result["result"]["id"]
        chart = api("GET", f"/api/v1/chart/{chart_id}", token=token)["result"]
        created.append((chart_id, chart["uuid"], title, description))
        print("chart", chart_id, title)

    intro = (
        "**Exploratory view of 22,699 yellow taxi trips in 2017.**\n\n"
        "Each chart names what the axis measures. Where two companies are compared, "
        "the company name is written on the chart, so the comparison does not depend on color alone.\n\n"
        "A typical trip is about **1.6 miles**, **11 minutes**, and **$12**. "
        "The spread of points and the long bars at the low end show that. "
        "A few trips are far outside that pattern: 0 miles with a charge, a 24 hour duration, "
        "and a total of $1,200.29.\n\n"
        "Under each cloud of points is a spectrum of the same measure. "
        "Read the horizontal axis as a frequency: 1 means the pattern repeats once a week. "
        "The height is the size of that rise and fall. "
        "A single tall peak is a calendar rhythm. A low jagged line means the cloud is one trip differing from the next.\n\n"
        "The separate board **NYC TLC: distance and total fare** is the scatter plot of miles against the total charge."
    )
    children = ["ROW-intro"]
    layout = {
        "DASHBOARD_VERSION_KEY": "v2",
        "ROOT_ID": {"type": "ROOT", "id": "ROOT_ID", "children": ["GRID_ID"]},
        "GRID_ID": {"type": "GRID", "id": "GRID_ID", "children": children, "parents": ["ROOT_ID"]},
        "HEADER_ID": {"type": "HEADER", "id": "HEADER_ID", "meta": {"text": DASHBOARD_TITLE}},
        "ROW-intro": {
            "type": "ROW",
            "id": "ROW-intro",
            "children": ["MARKDOWN-intro"],
            "parents": ["ROOT_ID", "GRID_ID"],
            "meta": {"background": "BACKGROUND_TRANSPARENT"},
        },
        "MARKDOWN-intro": {
            "type": "MARKDOWN",
            "id": "MARKDOWN-intro",
            "children": [],
            "parents": ["ROOT_ID", "GRID_ID", "ROW-intro"],
            "meta": {"width": 12, "height": 32, "code": intro},
        },
    }
    for chart_id, chart_uuid, title, description in created:
        row_id = f"ROW-{chart_id}"
        note_id = f"MARKDOWN-{chart_id}"
        chart_key = f"CHART-{chart_id}"
        children.extend([row_id])
        layout[row_id] = {
            "type": "ROW",
            "id": row_id,
            "children": [note_id, chart_key],
            "parents": ["ROOT_ID", "GRID_ID"],
            "meta": {"background": "BACKGROUND_TRANSPARENT"},
        }
        layout[note_id] = {
            "type": "MARKDOWN",
            "id": note_id,
            "children": [],
            "parents": ["ROOT_ID", "GRID_ID", row_id],
            "meta": {"width": 3, "height": 50, "code": f"**{title}**\n\n{description}"},
        }
        layout[chart_key] = {
            "type": "CHART",
            "id": chart_key,
            "children": [],
            "parents": ["ROOT_ID", "GRID_ID", row_id],
            "meta": {"chartId": chart_id, "uuid": chart_uuid, "sliceName": title, "width": 9, "height": 50},
        }
    layout["GRID_ID"]["children"] = children
    current = api("GET", f"/api/v1/dashboard/{dashboard_id}", token=token)["result"]
    metadata = json.loads(current.get("json_metadata") or "{}")
    metadata["global_chart_configuration"] = {
        "scope": {"rootPath": ["ROOT_ID"], "excluded": []},
        "chartsInScope": [chart_id for chart_id, _, _, _ in created],
    }
    api(
        "PUT",
        f"/api/v1/dashboard/{dashboard_id}",
        {
            "dashboard_title": DASHBOARD_TITLE,
            "published": True,
            "position_json": json.dumps(layout),
            "json_metadata": json.dumps(metadata),
        },
        token=token,
        csrf=csrf,
    )
    print("READY", f"{BASE}/superset/dashboard/{dashboard_id}/")


if __name__ == "__main__":
    main()
