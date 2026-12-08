"""Publish Waze sessions-versus-drives scatter to local Superset."""

import json
import os
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd

BASE = os.environ.get("SUPERSET_URL", "http://127.0.0.1:8088")
ROOT = Path(__file__).resolve().parent
CSV_SRC = ROOT / "waze_dataset.csv"
WORK = ROOT / "outputs"
TABLE = "waze_eda_points"
DASHBOARD_TITLE = "Waze: sessions and drives"
ALL_TITLE = "All users: sessions and drives"
LABELED_TITLE = "Labeled users: sessions and drives by churn status"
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
    user_id integer NOT NULL,
    sessions double precision NOT NULL,
    plot_sessions double precision NOT NULL,
    drives double precision NOT NULL,
    label text NOT NULL,
    has_label smallint NOT NULL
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
        "user_id": range(1, len(raw) + 1),
        "sessions": raw["sessions"].astype(float),
        "drives": raw["drives"].astype(float),
        "label": raw["label"].fillna("unknown").astype(str),
        "has_label": raw["label"].notna().astype(int),
    })
    # Tiny unique offset so identical session counts stay separate points.
    points["plot_sessions"] = points["sessions"] + points["user_id"] * 1e-8
    load_frame(points[["user_id", "sessions", "plot_sessions", "drives", "label", "has_label"]])

    login = api("POST", "/api/v1/security/login",
                {"username": "admin", "password": "admin", "provider": "db", "refresh": True})
    token = login["access_token"]
    csrf = api("GET", "/api/v1/security/csrf_token/", token=token)["result"]
    databases = api("GET", "/api/v1/database/?q=(page:0,page_size:20)", token=token)["result"]
    database_id = next(item["id"] for item in databases if item["database_name"] == "examples")
    datasets = api("GET", "/api/v1/dataset/?q=(page:0,page_size:200)", token=token)["result"]
    dataset_id = next((item["id"] for item in datasets if item["table_name"] == TABLE), None)
    if dataset_id is None:
        created = api("POST", "/api/v1/dataset/",
                      {"database": database_id, "schema": "public", "table_name": TABLE},
                      token=token, csrf=csrf)
        dataset_id = created.get("id") or created["result"]["id"]
    else:
        api("PUT", f"/api/v1/dataset/{dataset_id}/refresh", token=token, csrf=csrf)

    dashboards = api("GET", "/api/v1/dashboard/?q=(page:0,page_size:100)", token=token)["result"]
    dashboard = next((item for item in dashboards if item["dashboard_title"] == DASHBOARD_TITLE), None)
    if dashboard is None:
        created = api("POST", "/api/v1/dashboard/",
                      {"dashboard_title": DASHBOARD_TITLE, "published": True},
                      token=token, csrf=csrf)
        dashboard_id = created.get("id") or created["result"]["id"]
    else:
        dashboard_id = dashboard["id"]

    charts = api("GET", "/api/v1/chart/?q=(page:0,page_size:200)", token=token)["result"]
    for item in charts:
        if item["slice_name"] in {ALL_TITLE, LABELED_TITLE}:
            api("DELETE", f"/api/v1/chart/{item['id']}", token=token, csrf=csrf)

    def scatter_params(extra_filters, groupby=None):
        return {
            "viz_type": "echarts_timeseries_scatter",
            "datasource": f"{dataset_id}__table",
            "x_axis": "plot_sessions",
            "x_axis_sort": "plot_sessions",
            "x_axis_sort_asc": True,
            "metrics": [metric("drives", "Drives")],
            "groupby": groupby or [],
            "adhoc_filters": extra_filters,
            "row_limit": 20000,
            "show_legend": bool(groupby),
            "markerEnabled": True,
            "markerSize": 4,
            "y_axis_format": ",.0f",
            "xAxisNumberFormat": ",.0f",
            "x_axis_title": "Sessions (app opens in the month)",
            "y_axis_title": "Drives (at least 1 km in the month)",
            "y_axis_title_margin": 70,
            "x_axis_title_margin": 40,
            "color_scheme": "supersetColors",
            "rich_tooltip": True,
            "zoomable": True,
        }

    labeled_filter = [{
        "clause": "WHERE",
        "expressionType": "SIMPLE",
        "subject": "has_label",
        "operator": "==",
        "comparator": 1,
        "operatorId": "EQUALS",
    }]
    chart_specs = [
        (ALL_TITLE, scatter_params([]),
         "Each point is one user. Sessions are app opens. Drives are trips of at least 1 km."),
        (LABELED_TITLE, scatter_params(labeled_filter, ["label"]),
         "Only users with a retained or churned label. The legend names each group."),
    ]
    created = []
    for slice_name, params, description in chart_specs:
        result = api(
            "POST", "/api/v1/chart/",
            {
                "slice_name": slice_name,
                "description": description,
                "viz_type": "echarts_timeseries_scatter",
                "datasource_id": dataset_id,
                "datasource_type": "table",
                "params": json.dumps(params),
                "dashboards": [dashboard_id],
            },
            token=token, csrf=csrf,
        )
        chart_id = result.get("id") or result["result"]["id"]
        chart = api("GET", f"/api/v1/chart/{chart_id}", token=token)["result"]
        created.append((chart_id, chart["uuid"], slice_name, description))
        print("chart", chart_id, slice_name)

    intro = (
        "**Each point is one Waze user in the month.**\n\n"
        "The horizontal axis is sessions (app opens). The vertical axis is drives "
        "(trips of at least 1 km). Chidi asked for this scatter as a companion to the Python EDA.\n\n"
        "The first chart shows every user. The second keeps labeled users and names retained "
        "versus churned on the legend, so the comparison does not depend on color alone."
    )
    children = ["ROW-intro"]
    layout = {
        "DASHBOARD_VERSION_KEY": "v2",
        "ROOT_ID": {"type": "ROOT", "id": "ROOT_ID", "children": ["GRID_ID"]},
        "GRID_ID": {"type": "GRID", "id": "GRID_ID", "children": children, "parents": ["ROOT_ID"]},
        "HEADER_ID": {"type": "HEADER", "id": "HEADER_ID", "meta": {"text": DASHBOARD_TITLE}},
        "ROW-intro": {
            "type": "ROW", "id": "ROW-intro", "children": ["MARKDOWN-intro"],
            "parents": ["ROOT_ID", "GRID_ID"],
            "meta": {"background": "BACKGROUND_TRANSPARENT"},
        },
        "MARKDOWN-intro": {
            "type": "MARKDOWN", "id": "MARKDOWN-intro", "children": [],
            "parents": ["ROOT_ID", "GRID_ID", "ROW-intro"],
            "meta": {"width": 12, "height": 28, "code": intro},
        },
    }
    for chart_id, chart_uuid, slice_name, description in created:
        row_id = f"ROW-{chart_id}"
        note_id = f"MARKDOWN-{chart_id}"
        chart_key = f"CHART-{chart_id}"
        children.append(row_id)
        layout[row_id] = {
            "type": "ROW", "id": row_id, "children": [note_id, chart_key],
            "parents": ["ROOT_ID", "GRID_ID"],
            "meta": {"background": "BACKGROUND_TRANSPARENT"},
        }
        layout[note_id] = {
            "type": "MARKDOWN", "id": note_id, "children": [],
            "parents": ["ROOT_ID", "GRID_ID", row_id],
            "meta": {"width": 3, "height": 55, "code": f"**{slice_name}**\n\n{description}"},
        }
        layout[chart_key] = {
            "type": "CHART", "id": chart_key, "children": [],
            "parents": ["ROOT_ID", "GRID_ID", row_id],
            "meta": {"chartId": chart_id, "uuid": chart_uuid, "sliceName": slice_name, "width": 9, "height": 55},
        }
    layout["GRID_ID"]["children"] = children
    current = api("GET", f"/api/v1/dashboard/{dashboard_id}", token=token)["result"]
    metadata = json.loads(current.get("json_metadata") or "{}")
    metadata["global_chart_configuration"] = {
        "scope": {"rootPath": ["ROOT_ID"], "excluded": []},
        "chartsInScope": [item[0] for item in created],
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
