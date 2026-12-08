"""Publish the NYC TLC distance-versus-fare scatter plot to local Superset.

Each row is one trip. plot_miles is the recorded distance plus a tiny
offset so two trips with the same mileage stay separate points. The
offset is far below one hundredth of a mile, and the axis is labeled
in miles.
"""

import json
import os
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd

BASE = os.environ.get("SUPERSET_URL", "http://127.0.0.1:8088")
ROOT = Path(__file__).resolve().parent
CSV_SRC = Path(os.environ.get(
    "TLC_CSV",
    r"D:\Coursera\Course 2\2017_Yellow_Taxi_Trip_Data.csv",
))
WORK = ROOT / "outputs"
TABLE = "nyc_tlc_trip_points"
DASHBOARD_TITLE = "NYC TLC: distance and total fare"
ALL_TITLE = "All trips: distance and total amount"
TYPICAL_TITLE = "Most trips: 0 to 10 miles, $0 to $80"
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


def metric(column, label):
    return {
        "aggregate": "AVG",
        "column": {"column_name": column},
        "expressionType": "SIMPLE",
        "hasCustomLabel": True,
        "label": label,
        "optionName": "metric_" + column,
        "sqlExpression": None,
    }


def load_frame(frame):
    csv_path = WORK / f"_{TABLE}.csv"
    frame.to_csv(csv_path, index=False)
    subprocess.run(["docker", "cp", str(csv_path), f"superset_db:/tmp/{TABLE}.csv"], check=True)
    subprocess.run(["docker", "exec", "superset_db", "chmod", "644", f"/tmp/{TABLE}.csv"], check=True)
    sql = f"""
DROP TABLE IF EXISTS public.{TABLE};
CREATE TABLE public.{TABLE} (
    trip_id integer NOT NULL,
    miles double precision NOT NULL,
    plot_miles double precision NOT NULL,
    total_amount double precision NOT NULL,
    typical smallint NOT NULL
);
\\copy public.{TABLE} FROM '/tmp/{TABLE}.csv' WITH (FORMAT csv, HEADER true)
GRANT SELECT ON public.{TABLE} TO examples;
"""
    subprocess.run(
        ["docker", "exec", "-i", "superset_db", "psql", "-U", "superset", "-d", "examples", "-v", "ON_ERROR_STOP=1"],
        input=sql.encode(),
        check=True,
    )
    print("loaded", TABLE, len(frame))


def main():
    raw = pd.read_csv(CSV_SRC)
    points = pd.DataFrame({
        "trip_id": range(1, len(raw) + 1),
        "miles": raw["trip_distance"].astype(float),
        "total_amount": raw["total_amount"].astype(float),
    })
    points["plot_miles"] = points["miles"] + points["trip_id"] * 1e-8
    points["typical"] = (
        (points["miles"] <= 10) & (points["total_amount"].between(0, 80))
    ).astype(int)
    if points.duplicated("plot_miles").any():
        raise SystemExit("plot_miles is not unique")
    if points.isna().any().any():
        raise SystemExit("scatter table has nulls")
    load_frame(points[["trip_id", "miles", "plot_miles", "total_amount", "typical"]])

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
    dataset_id = next((item["id"] for item in datasets if item["table_name"] == TABLE), None)
    if dataset_id is None:
        created = api(
            "POST",
            "/api/v1/dataset/",
            {"database": database_id, "schema": "public", "table_name": TABLE},
            token=token,
            csrf=csrf,
        )
        dataset_id = created.get("id") or created["result"]["id"]
        print("dataset created", dataset_id)
    else:
        api("PUT", f"/api/v1/dataset/{dataset_id}/refresh", token=token, csrf=csrf)
        print("dataset refreshed", dataset_id)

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

    charts = api("GET", "/api/v1/chart/?q=(page:0,page_size:200)", token=token)["result"]
    for item in charts:
        if item["slice_name"] in {ALL_TITLE, TYPICAL_TITLE, "Trip distance and total amount"}:
            api("DELETE", f"/api/v1/chart/{item['id']}", token=token, csrf=csrf)
            print("deleted chart", item["id"])

    def scatter_params(extra_filters):
        return {
            "viz_type": "echarts_timeseries_scatter",
            "datasource": f"{dataset_id}__table",
            "x_axis": "plot_miles",
            "x_axis_sort": "plot_miles",
            "x_axis_sort_asc": True,
            "metrics": [metric("total_amount", "Total amount ($)")],
            "groupby": [],
            "adhoc_filters": extra_filters,
            "row_limit": 30000,
            "show_legend": False,
            "markerEnabled": True,
            "markerSize": 4,
            "y_axis_format": "$,.2f",
            "xAxisNumberFormat": ",.2f",
            "x_axis_title": "Trip distance (miles)",
            "y_axis_title": "Total amount ($)",
            "y_axis_title_margin": 70,
            "x_axis_title_margin": 40,
            "color_scheme": "supersetColors",
            "rich_tooltip": True,
            "zoomable": True,
        }

    typical_filter = [{
        "clause": "WHERE",
        "expressionType": "SIMPLE",
        "subject": "typical",
        "operator": "==",
        "comparator": 1,
        "operatorId": "EQUALS",
    }]
    chart_specs = [
        (
            ALL_TITLE,
            scatter_params([]),
            "Every 2017 trip. Extreme charges stretch the scale, including $1,200.29.",
        ),
        (
            TYPICAL_TITLE,
            scatter_params(typical_filter),
            "The 94% of trips from 0 to 10 miles with a total from $0 to $80. The rising line is the usual fare.",
        ),
    ]
    created = []
    for slice_name, params, description in chart_specs:
        result = api(
            "POST",
            "/api/v1/chart/",
            {
                "slice_name": slice_name,
                "description": description,
                "viz_type": "echarts_timeseries_scatter",
                "datasource_id": dataset_id,
                "datasource_type": "table",
                "params": json.dumps(params),
                "dashboards": [dashboard_id],
            },
            token=token,
            csrf=csrf,
        )
        chart_id = result.get("id") or result["result"]["id"]
        chart = api("GET", f"/api/v1/chart/{chart_id}", token=token)["result"]
        created.append((chart_id, chart["uuid"], slice_name))
        print("chart", chart_id, slice_name)

    intro = (
        "**Each point is one taxi trip in 2017.**\n\n"
        "The horizontal axis is miles. The vertical axis is the total charged, in dollars. "
        "Cash tips are not included. Both charts use one color.\n\n"
        "The first chart shows every trip. A few extreme charges, including $1,200.29, "
        "stretch the scale, and a stack of trips sits on 0 miles with a charge still recorded.\n\n"
        "The second chart keeps the 21,371 trips (94%) that are 0 to 10 miles and $0 to $80. "
        "There, a longer trip costs more."
    )
    layout = {
        "DASHBOARD_VERSION_KEY": "v2",
        "ROOT_ID": {"type": "ROOT", "id": "ROOT_ID", "children": ["GRID_ID"]},
        "GRID_ID": {
            "type": "GRID",
            "id": "GRID_ID",
            "children": ["ROW-intro", "ROW-all", "ROW-typical"],
            "parents": ["ROOT_ID"],
        },
        "HEADER_ID": {
            "type": "HEADER",
            "id": "HEADER_ID",
            "meta": {"text": DASHBOARD_TITLE},
        },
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
            "meta": {"width": 12, "height": 28, "code": intro},
        },
    }
    for row_id, chart in (("ROW-all", created[0]), ("ROW-typical", created[1])):
        chart_id, chart_uuid, slice_name = chart
        chart_key = f"CHART-{chart_id}"
        layout[row_id] = {
            "type": "ROW",
            "id": row_id,
            "children": [chart_key],
            "parents": ["ROOT_ID", "GRID_ID"],
            "meta": {"background": "BACKGROUND_TRANSPARENT"},
        }
        layout[chart_key] = {
            "type": "CHART",
            "id": chart_key,
            "children": [],
            "parents": ["ROOT_ID", "GRID_ID", row_id],
            "meta": {
                "chartId": chart_id,
                "uuid": chart_uuid,
                "sliceName": slice_name,
                "width": 12,
                "height": 64,
            },
        }
    chart_id = created[0][0]
    current = api("GET", f"/api/v1/dashboard/{dashboard_id}", token=token)["result"]
    metadata = json.loads(current.get("json_metadata") or "{}")
    metadata["global_chart_configuration"] = {
        "scope": {"rootPath": ["ROOT_ID"], "excluded": []},
        "chartsInScope": [item[0] for item in created],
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
