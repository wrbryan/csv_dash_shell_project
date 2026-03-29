import argparse
from pathlib import Path

import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dash_table, dcc, html


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Launch a reusable Dash shell for any CSV file."
    )
    parser.add_argument(
        "--csv",
        default="data/sample.csv",
        help="Path to the CSV file to load. Defaults to data/sample.csv",
    )
    parser.add_argument(
        "--title",
        default="CSV Dashboard Shell",
        help="Dashboard title shown in the app header.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8050,
        help="Port for the Dash app. Defaults to 8050.",
    )
    return parser.parse_args()


def load_csv(path: str) -> pd.DataFrame:
    csv_path = Path(path)
    if not csv_path.exists() or not csv_path.is_file():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    df = pd.read_csv(csv_path)

    # Coerce numeric-like object columns while preserving text-heavy columns.
    for col in df.columns:
        if df[col].dtype == "object":
            converted = pd.to_numeric(df[col], errors="coerce")
            if converted.notna().sum() >= int(0.9 * max(len(df), 1)):
                df[col] = converted

    return df


def build_app(df: pd.DataFrame, title: str, csv_path: str) -> Dash:
    app = Dash(external_stylesheets=[dbc.themes.FLATLY])

    numeric_columns = [
        col for col in df.columns if pd.api.types.is_numeric_dtype(df[col])
    ]
    categorical_columns = [col for col in df.columns if col not in numeric_columns]

    x_default = numeric_columns[0] if numeric_columns else df.columns[0]
    y_default = (
        numeric_columns[1]
        if len(numeric_columns) > 1
        else (numeric_columns[0] if numeric_columns else None)
    )
    color_default = categorical_columns[0] if categorical_columns else None

    app.layout = dbc.Container(
        [
            html.H1(title, className="mt-4 mb-1"),
            html.P(f"Source CSV: {Path(csv_path).resolve()}", className="text-muted"),
            dbc.Row(
                [
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.H6("Rows", className="card-subtitle text-muted"),
                                    html.H3(f"{len(df):,}", className="mb-0"),
                                ]
                            )
                        ),
                        md=3,
                    ),
                    dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    html.H6(
                                        "Columns", className="card-subtitle text-muted"
                                    ),
                                    html.H3(f"{len(df.columns):,}", className="mb-0"),
                                ]
                            )
                        ),
                        md=3,
                    ),
                ],
                className="mb-3",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        [
                            html.Label("X column"),
                            dcc.Dropdown(
                                id="x-column",
                                options=[{"label": c, "value": c} for c in df.columns],
                                value=x_default,
                                clearable=False,
                            ),
                        ],
                        md=3,
                    ),
                    dbc.Col(
                        [
                            html.Label("Y column"),
                            dcc.Dropdown(
                                id="y-column",
                                options=[
                                    {"label": c, "value": c} for c in numeric_columns
                                ],
                                value=y_default,
                                clearable=True,
                                placeholder="Optional for histogram/bar",
                            ),
                        ],
                        md=3,
                    ),
                    dbc.Col(
                        [
                            html.Label("Color column"),
                            dcc.Dropdown(
                                id="color-column",
                                options=[{"label": "None", "value": ""}]
                                + [{"label": c, "value": c} for c in df.columns],
                                value=color_default or "",
                                clearable=False,
                            ),
                        ],
                        md=3,
                    ),
                    dbc.Col(
                        [
                            html.Label("Chart type"),
                            dcc.Dropdown(
                                id="chart-type",
                                options=[
                                    {"label": "Histogram", "value": "histogram"},
                                    {"label": "Bar (counts)", "value": "bar"},
                                    {"label": "Scatter", "value": "scatter"},
                                    {"label": "Box", "value": "box"},
                                ],
                                value="histogram",
                                clearable=False,
                            ),
                        ],
                        md=3,
                    ),
                ],
                className="mb-4",
            ),
            dcc.Graph(id="main-chart"),
            html.H4("Data Preview", className="mt-4"),
            dash_table.DataTable(
                data=df.head(20).to_dict("records"),
                columns=[{"name": c, "id": c} for c in df.columns],
                page_size=10,
                style_table={"overflowX": "auto"},
                style_cell={
                    "fontFamily": "monospace",
                    "fontSize": 12,
                    "textAlign": "left",
                },
            ),
        ],
        fluid=True,
    )

    @app.callback(
        Output("main-chart", "figure"),
        Input("chart-type", "value"),
        Input("x-column", "value"),
        Input("y-column", "value"),
        Input("color-column", "value"),
    )
    def update_chart(
        chart_type: str,
        x_col: str,
        y_col: str | None,
        color_col: str,
    ):
        selected_color = color_col if color_col else None

        if chart_type == "histogram":
            return px.histogram(
                df,
                x=x_col,
                color=selected_color,
                title=f"Histogram of {x_col}",
            )

        if chart_type == "bar":
            value_counts = (
                df[x_col]
                .astype(str)
                .value_counts(dropna=False)
                .reset_index()
                .rename(columns={"index": x_col, x_col: "count"})
                .head(30)
            )
            return px.bar(
                value_counts,
                x=x_col,
                y="count",
                title=f"Top Values for {x_col}",
            )

        if chart_type == "scatter":
            if y_col is None:
                return px.scatter(title="Select a Y column for scatter plots.")
            return px.scatter(
                df,
                x=x_col,
                y=y_col,
                color=selected_color,
                title=f"{y_col} vs {x_col}",
            )

        if y_col is None:
            return px.box(title="Select a Y column for box plots.")

        return px.box(
            df,
            x=x_col,
            y=y_col,
            color=selected_color,
            title=f"Box Plot: {y_col} by {x_col}",
        )

    return app


def main() -> None:
    args = parse_args()
    df = load_csv(args.csv)
    app = build_app(df, args.title, args.csv)
    app.run(debug=True, port=args.port)


if __name__ == "__main__":
    main()
