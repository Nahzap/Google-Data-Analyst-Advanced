"""Publish a stakeholder-friendly Waze EDA dashboard to local Superset.

Charts use named groups and plain axis titles so the story does not depend on color.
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
CSV_SRC = ROOT / "waze_dataset.csv"
WORK = ROOT / "outputs"
DASHBOARD_TITLE = "Waze: stakeholder EDA"
OPENER = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())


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
        "optionName": f"metric_{column}_{aggregate.lower()}",
        "sqlExpression": None,
    }


def load_frame(frame, table, column_sql):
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
    labeled = raw.dropna(subset=["label"]).copy()
    labeled["km_per_driving_day"] = (
        labeled["driven_km_drives"] / labeled["driving_days"].replace(0, np.nan)
    )

    status = (
        raw.assign(status=raw["label"].fillna("unlabeled"))
        .groupby("status", as_index=False)
        .size()
        .rename(columns={"size": "users"})
    )
    status["status_order"] = status["status"].map(
        {"retained": "1 · Retained", "churned": "2 · Churned", "unlabeled": "3 · Unlabeled"}
    )
    status = status.sort_values("status_order")

    medians = (
        labeled.groupby("label", as_index=False)
        .agg(
            median_sessions=("sessions", "median"),
            median_drives=("drives", "median"),
            median_activity_days=("activity_days", "median"),
            median_driving_days=("driving_days", "median"),
            median_km_per_driving_day=("km_per_driving_day", "median"),
            users=("ID", "size"),
        )
    )
    medians["label_order"] = medians["label"].map(
        {"retained": "1 · Retained", "churned": "2 · Churned"}
    )
    medians = medians.sort_values("label_order")

    by_device = (
        labeled.groupby(["label", "device"], as_index=False)
        .size()
        .rename(columns={"size": "users"})
    )
    by_device["label_order"] = by_device["label"].map(
        {"retained": "1 · Retained", "churned": "2 · Churned"}
    )
    by_device = by_device.sort_values(["label_order", "device"])

    # Day counts for stacked-style comparison of opens vs drives.
    day_rows = []
    for day in range(0, 32):
        day_rows.append({
            "day_count": day,
            "users_opened_app": int((raw["activity_days"] == day).sum()),
            "users_drove": int((raw["driving_days"] == day).sum()),
        })
    by_day = pd.DataFrame(day_rows)

    # Scatter helper table with unique x for sessions.
    points = pd.DataFrame({
        "user_id": range(1, len(labeled) + 1),
        "sessions": labeled["sessions"].astype(float).to_numpy(),
        "drives": labeled["drives"].astype(float).to_numpy(),
        "label": labeled["label"].astype(str).to_numpy(),
    })
    points["plot_sessions"] = points["sessions"] + points["user_id"] * 1e-8

    load_frame(
        status[["status_order", "users"]],
        "waze_stake_status",
        "status_order text NOT NULL, users integer NOT NULL",
    )
    load_frame(
        medians[[
            "label_order", "median_sessions", "median_drives", "median_activity_days",
            "median_driving_days", "median_km_per_driving_day", "users",
        ]],
        "waze_stake_medians",
        "label_order text NOT NULL, median_sessions double precision NOT NULL, "
        "median_drives double precision NOT NULL, median_activity_days double precision NOT NULL, "
        "median_driving_days double precision NOT NULL, "
        "median_km_per_driving_day double precision NOT NULL, users integer NOT NULL",
    )
    load_frame(
        by_device[["label_order", "device", "users"]],
        "waze_stake_device",
        "label_order text NOT NULL, device text NOT NULL, users integer NOT NULL",
    )
    load_frame(
        by_day,
        "waze_stake_days",
        "day_count integer NOT NULL, users_opened_app integer NOT NULL, users_drove integer NOT NULL",
    )
    load_frame(
        points[["user_id", "sessions", "plot_sessions", "drives", "label"]],
        "waze_stake_points",
        "user_id integer NOT NULL, sessions double precision NOT NULL, "
        "plot_sessions double precision NOT NULL, drives double precision NOT NULL, label text NOT NULL",
    )


def main():
    prepare()
    login = api(
        "POST", "/api/v1/security/login",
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
                "POST", "/api/v1/dataset/",
                {"database": database_id, "schema": "public", "table_name": table_name},
                token=token, csrf=csrf,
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
            "waze_stake_status",
            "waze_stake_medians",
            "waze_stake_device",
            "waze_stake_days",
            "waze_stake_points",
        ]
    }

    dashboards = api("GET", "/api/v1/dashboard/?q=(page:0,page_size:100)", token=token)["result"]
    dashboard = next((item for item in dashboards if item["dashboard_title"] == DASHBOARD_TITLE), None)
    if dashboard is None:
        created = api(
            "POST", "/api/v1/dashboard/",
            {"dashboard_title": DASHBOARD_TITLE, "published": True},
            token=token, csrf=csrf,
        )
        dashboard_id = created.get("id") or created["result"]["id"]
    else:
        dashboard_id = dashboard["id"]

    def bar(dataset_key, x_axis, column, label, y_title, number_format=",.0f", groupby=None):
        return {
            "viz_type": "echarts_timeseries_bar",
            "datasource": f"{dataset_ids[dataset_key]}__table",
            "x_axis": x_axis,
            "x_axis_sort": x_axis,
            "x_axis_sort_asc": True,
            "metrics": [metric(column, label, "AVG")],
            "groupby": groupby or [],
            "adhoc_filters": [],
            "row_limit": 500,
            "show_legend": bool(groupby),
            "y_axis_format": number_format,
            "x_axis_title": "",
            "y_axis_title": y_title,
            "y_axis_title_margin": 60,
            "xAxisLabelRotation": 0,
            "color_scheme": "supersetColors",
            "orientation": "vertical",
            "rich_tooltip": True,
        }

    def scatter():
        return {
            "viz_type": "echarts_timeseries_scatter",
            "datasource": f"{dataset_ids['waze_stake_points']}__table",
            "x_axis": "plot_sessions",
            "x_axis_sort": "plot_sessions",
            "x_axis_sort_asc": True,
            "metrics": [metric("drives", "Drives", "AVG")],
            "groupby": ["label"],
            "adhoc_filters": [],
            "row_limit": 20000,
            "show_legend": True,
            "markerEnabled": True,
            "markerSize": 4,
            "y_axis_format": ",.0f",
            "xAxisNumberFormat": ",.0f",
            "x_axis_title": "Sessions (app opens this month)",
            "y_axis_title": "Drives (trips of at least 1 km)",
            "y_axis_title_margin": 70,
            "x_axis_title_margin": 40,
            "color_scheme": "supersetColors",
            "rich_tooltip": True,
            "zoomable": True,
        }

    # Dual metric day chart: two separate bars for opens and drives.
    def day_bar(column, label, y_title):
        return bar("waze_stake_days", "day_count", column, label, y_title)

    specs = [
        (
            "Users by status",
            "waze_stake_status",
            "echarts_timeseries_bar",
            bar("waze_stake_status", "status_order", "users", "Users", "Users"),
            "How many users stayed, left, or have no label yet. Retained is the largest group. About 700 users are unlabeled.",
        ),
        (
            "Median days the app was opened",
            "waze_stake_medians",
            "echarts_timeseries_bar",
            bar("waze_stake_medians", "label_order", "median_activity_days", "Median days", "Median days"),
            "Retained users open the app on about 17 days. Churned users open it on about 8 days.",
        ),
        (
            "Median days with a drive",
            "waze_stake_medians",
            "echarts_timeseries_bar",
            bar("waze_stake_medians", "label_order", "median_driving_days", "Median days", "Median days"),
            "Retained users drive on about 14 days. Churned users drive on about 6 days.",
        ),
        (
            "Median kilometers per driving day",
            "waze_stake_medians",
            "echarts_timeseries_bar",
            bar(
                "waze_stake_medians", "label_order", "median_km_per_driving_day",
                "Median km per driving day", "Median km per driving day", ",.0f",
            ),
            "When churned users do drive, they go farther: about 523 km per driving day versus about 273 for retained users.",
        ),
        (
            "Median sessions and drives",
            "waze_stake_medians",
            "echarts_timeseries_bar",
            bar("waze_stake_medians", "label_order", "median_sessions", "Median sessions", "Median count"),
            "Median sessions are similar (about 56 to 59). The big gap is how many days people show up, not the raw session count alone.",
        ),
        (
            "Users by device and status",
            "waze_stake_device",
            "echarts_timeseries_bar",
            bar("waze_stake_device", "label_order", "users", "Users", "Users", groupby=["device"]),
            "iPhone and Android appear in both groups. Device alone does not explain churn. The legend names each phone type.",
        ),
        (
            "How many users opened the app on each day count",
            "waze_stake_days",
            "echarts_timeseries_bar",
            day_bar("users_opened_app", "Users", "Users"),
            "Each bar is a day count from 0 to 31. The shape is fairly flat: people open the app on many different numbers of days.",
        ),
        (
            "How many users drove on each day count",
            "waze_stake_days",
            "echarts_timeseries_bar",
            day_bar("users_drove", "Users", "Users"),
            "Driving days pile up at the low end more than app-open days. Many users drive on fewer days than they open the app.",
        ),
        (
            "Sessions versus drives",
            "waze_stake_points",
            "echarts_timeseries_scatter",
            scatter(),
            "Each point is one labeled user. The legend names retained and churned. More sessions usually mean more drives.",
        ),
    ]

    charts = api("GET", "/api/v1/chart/?q=(page:0,page_size:300)", token=token)["result"]
    names = {title for title, _, _, _, _ in specs}
    for item in charts:
        if item["slice_name"] in names:
            api("DELETE", f"/api/v1/chart/{item['id']}", token=token, csrf=csrf)
            print("deleted", item["id"], item["slice_name"])

    created = []
    for title, dataset_key, viz_type, params, description in specs:
        result = api(
            "POST", "/api/v1/chart/",
            {
                "slice_name": title,
                "description": description,
                "viz_type": viz_type,
                "datasource_id": dataset_ids[dataset_key],
                "datasource_type": "table",
                "params": json.dumps(params),
                "dashboards": [dashboard_id],
            },
            token=token, csrf=csrf,
        )
        chart_id = result.get("id") or result["result"]["id"]
        chart = api("GET", f"/api/v1/chart/{chart_id}", token=token)["result"]
        created.append((chart_id, chart["uuid"], title, description))
        print("chart", chart_id, title)

    intro = (
        "**Waze user churn — easy view for stakeholders**\n\n"
        "This board uses **14,999** users from one month. "
        "About **18%** of labeled users churned. **700** users have no label yet.\n\n"
        "Read each chart from left to right. Group names are written on the axis or legend, "
        "so the story does not depend on color alone.\n\n"
        "**Main takeaway:** churned users open the app on fewer days, but when they drive "
        "they travel more kilometers per day. Phone type (iPhone vs Android) is not the split."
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
            "meta": {"width": 12, "height": 36, "code": intro},
        },
    }
    for chart_id, chart_uuid, title, description in created:
        row_id = f"ROW-{chart_id}"
        note_id = f"MARKDOWN-{chart_id}"
        chart_key = f"CHART-{chart_id}"
        children.append(row_id)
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
            "meta": {"width": 3, "height": 48, "code": f"**{title}**\n\n{description}"},
        }
        layout[chart_key] = {
            "type": "CHART",
            "id": chart_key,
            "children": [],
            "parents": ["ROOT_ID", "GRID_ID", row_id],
            "meta": {
                "chartId": chart_id,
                "uuid": chart_uuid,
                "sliceName": title,
                "width": 9,
                "height": 48,
            },
        }
    layout["GRID_ID"]["children"] = children
    current = api("GET", f"/api/v1/dashboard/{dashboard_id}", token=token)["result"]
    metadata = json.loads(current.get("json_metadata") or "{}")
    metadata["global_chart_configuration"] = {
        "scope": {"rootPath": ["ROOT_ID"], "excluded": []},
        "chartsInScope": [chart_id for chart_id, _, _, _ in created],
    }
    api(
        "PUT", f"/api/v1/dashboard/{dashboard_id}",
        {
            "dashboard_title": DASHBOARD_TITLE,
            "published": True,
            "position_json": json.dumps(layout),
            "json_metadata": json.dumps(metadata),
        },
        token=token, csrf=csrf,
    )
    print("READY", f"{BASE}/superset/dashboard/{dashboard_id}/")


if __name__ == "__main__":
    main()
