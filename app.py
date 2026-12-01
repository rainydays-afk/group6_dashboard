import pathlib
import dash
from dash import dcc, html, dash_table
import dash_bootstrap_components as dbc
import numpy as np
import pandas as pd
import plotly.express as px

# 1. Initialize Dash App with Slate Theme + Trendy Google Font
app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.SLATE,
        "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap"
    ],
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}]
)
app.title = "Streaming Services Showdown"
server = app.server

try:
    project_dir = pathlib.Path(__file__).parent
    df = pd.read_csv(project_dir / "dataset" / "cleaned_streaming_catalog.csv")

    df.columns = df.columns.str.title()
    if "Imdb_Rating" in df.columns:
        df = df.rename(columns={"Imdb_Rating": "IMDb_Rating"})

    if "Country" not in df.columns:
        print("⚠️ 'Country' column missing from clean file. Running auto-merge...")
        try:
            df_raw = pd.read_csv(project_dir / "dataset" / "streaming_catalog.csv")
            df_raw.columns = df_raw.columns.str.title()
            country_map = (
                df_raw.drop_duplicates(subset=["Title"])
                .set_index("Title")["Country"]
            )
            df["Country"] = df["Title"].map(country_map)
            print("✔️ Country auto-merge successful!")
        except Exception as merge_err:
            print(f"❌ Auto-merge failed: {merge_err}")

    genres_list = sorted(df["Genre"].dropna().unique())
    platforms_list = sorted(df["Platform"].dropna().unique())
    content_types = sorted(df["Content_Type"].dropna().unique())
    min_year = int(df["Release_Year"].min())
    max_year = int(df["Release_Year"].max())
except Exception as e:
    print(f"Error loading dataset: {e}")
    genres_list = ["Drama", "Comedy", "Action", "Thriller"]
    platforms_list = ["Netflix", "Disney+", "Amazon Prime Video", "Hulu"]
    content_types = ["Movie", "TV Show"]
    min_year, max_year = 1980, 2026

COLORS = {
    "background": "#0E0E10",
    "card_bg": "#18181B",
    "text": "#FFFFFF",
    "accent": "#A855F7",
    "muted": "#A1A1AA",
    "red_accent": "#EF4444",
    "gold_accent": "#F59E0B",
    "cyan_accent": "#00C9FF",
}

FONT_STYLE = {
    "fontFamily": '"Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
}

app.layout = dbc.Container(
    fluid=True,
    style={
        "backgroundColor": COLORS["background"],
        "color": COLORS["text"],
        "minHeight": "100vh",
        "padding": "30px",
        **FONT_STYLE,
    },
    children=[
        dcc.Store(id="selected-country-store", data=None),

        # Row 1: Header Section
        dbc.Row(
            align="center",
            className="mb-4",
            children=[
                dbc.Col(
                    className="text-center",
                    children=[
                        html.Span(
                            "GROUP 6",
                            style={
                                'color': COLORS['accent'],
                                'fontWeight': '700',
                                'letterSpacing': '2px',
                                'fontSize': '12px',
                                'border': f"1px solid {COLORS['accent']}",
                                'borderRadius': '20px',
                                'padding': '4px 16px',
                                'display': 'inline-block',
                                'marginBottom': '15px',
                                'opacity': '0.9'
                            }
                        ),
                        html.H1(
                            "🎬 The Streaming Landscape Showdown",
                            style={
                                "fontWeight": "800",
                                "color": COLORS["text"],
                                "letterSpacing": "-1.5px",
                                "fontSize": "38px"
                            },
                        ),
                        html.P(
                            "Analyzing Content Diversity, Quality, and Value across Platforms",
                            className="lead mb-2",
                            style={"color": COLORS["muted"], "fontWeight": "400"},
                        ),
                        html.H5(
                            "Research Question: How do streaming platforms balance catalog volume against content quality, and which regions produce the highest-rated titles?",
                            style={
                                "color": COLORS["accent"],
                                "fontStyle": "italic",
                                "fontWeight": "400",
                                "fontSize": "16px",
                            },
                        ),
                        html.Hr(
                            style={
                                "borderColor": COLORS["accent"],
                                "borderWidth": "1px",
                                "opacity": "0.3",
                            }
                        ),
                    ],
                )
            ],
        ),

        # Row 2: Content Section
        dbc.Row(children=[
            # LEFT COLUMN (Filters)
            dbc.Col(
                    md=3,
                className="mb-4",
                style={
                    "position": "sticky",
                    "top": "20px",
                    "alignSelf": "flex-start",
                },
                children=[
                    dbc.Card(
                        style={
                            "backgroundColor": COLORS["card_bg"],
                            "borderColor": "#27272A",
                            "borderRadius": "12px",
                            "padding": "20px",
                            "marginBottom": "20px",
                        },
                        children=[
                            html.H4(
                                "⚙️ Filters",
                                className="card-title mb-4",
                                style={
                                    "color": COLORS["accent"],
                                    "fontWeight": "bold",
                                },
                            ),
                            # FILTER 1: Platform Dropdown
                            html.Div(
                                className="mb-4",
                                children=[
                                    html.Label(
                                        "Select Platforms:",
                                        style={
                                            "fontWeight": "600",
                                            "color": COLORS["text"],
                                            "fontSize": "14px",
                                        }   ,
                                    ),
                                    dcc.Dropdown(
                                        id="platform-dropdown",
                                        options=[
                                            {"label": p, "value": p}
                                        for p in platforms_list
                                    ],
                                    value=platforms_list,
                                    multi=True,
                                    placeholder="All Platforms",
                                    style={"color": "#000000"},
                                    ),
                                ],
                            ),
                            # FILTER 2: Genre Selector
                            html.Div(
                                className="mb-4",
                                children=[
                                    html.Label("Select Genre:", style={'fontWeight': '600', 'color': COLORS['text'], 'fontSize': '14px'}),
                                    dcc.Dropdown(
                                        id='genre-dropdown',
                                        options=[{'label': g, 'value': g} for g in genres_list],
                                        value=genres_list[0],
                                        clearable=True,
                                        placeholder="All Genres",
                                        style={'color': '#000000'}
                                    )
                                ]
                            ),
                            # FILTER 3: Content Type Radio Selector
                            html.Div(
                                className="mb-4",
                                children=[
                                    html.Label(
                                        "Content Type:",
                                        style={
                                            "fontWeight": "600",
                                            "color": COLORS["text"],
                                            "fontSize": "14px",
                                            "display": "block",
                                        },
                                    ),
                                    dcc.RadioItems(
                                        id="content-type-selector",
                                        options=[
                                            {"label": " All types", "value": "All"}
                                        ]
                                    +   [
                                            {"label": f" {t}", "value": t}
                                            for t in content_types
                                        ],
                                        value="All",
                                        labelStyle={
                                            "display": "inline-block",
                                            "marginRight": "15px",
                                            "color": "#FFFFFF",
                                            "fontSize": "14px",
                                        },
                                        style={"color": COLORS["text"]},
                                    ),
                                ],
                            ),
                            # FILTER 4: Release Year Slider
                            html.Div(
                                className="mb-4", # Spaced nicely
                                children=[
                                    html.Label(
                                    "Release Year Range:",
                                        style={
                                            "fontWeight": "600",
                                            "color": COLORS["text"],
                                            "fontSize": "14px",
                                        },
                                    ),
                                    dcc.RangeSlider(
                                        id="year-slider",
                                        min=min_year,
                                        max=max_year,
                                        value=[min_year, max_year],
                                        marks={
                                            year: {
                                                "label": str(year),
                                                "style": {"color": "#FFFFFF"},
                                            }
                                            for year in range(
                                                min_year, max_year + 1, 10
                                            )
                                        },
                                        step=1,
                                    ),
                                ],
                            ),
                            # FILTER 5: Minimum Quality Score Slider
                            html.Div(
                                className="mb-4",
                                children=[
                                    html.Div(
                                        style={
                                            "display": "flex",
                                            "justifyContent": "space-between",
                                            "alignItems": "center",
                                            "marginBottom": "10px"
                                        },
                                        children=[
                                            html.Label(
                                                "Minimum Rating:",
                                                style={
                                                    "fontWeight": "600",
                                                    "color": COLORS["text"],
                                                    "fontSize": "14px",
                                                    "margin": "0"
                                                }
                                            ),
                                            html.Span(
                                                "5.0+ ⭐",
                                                id="rating-val-display",
                                                style={
                                                    "color": COLORS["accent"],
                                                    "fontWeight": "800",
                                                    "fontSize": "14px"
                                                }
                                            )
                                        ]
                                    ),
                                    dcc.Slider(
                                        id="rating-slider",
                                        min=5.0,
                                        max=9.5,
                                        step=0.1,
                                        value=5.0,
                                        marks={
                                            5.0: {"label": "5.0", "style": {"color": "#A1A1AA"}},
                                            6.0: {"label": "6.0", "style": {"color": "#A1A1AA"}},
                                            7.0: {"label": "7.0", "style": {"color": "#A1A1AA"}},
                                            8.0: {"label": "8.0", "style": {"color": "#A1A1AA"}},
                                            9.0: {"label": "9.0", "style": {"color": "#A1A1AA"}},
                                        },
                                        tooltip={"always_visible": False}
                                    )
                                ]
                            ),
                            # Active Cross-Filter Display
                            html.Div(
                                id="active-country-display",
                                className="mt-3 text-center",
                                children=[
                                    html.Span(
                                        "🌍 Showing Global Data",
                                        id="active-country-text",
                                        style={
                                            "color": COLORS["gold_accent"],
                                            "fontSize": "13px",
                                            "fontWeight": "bold",
                                        },
                                    ),
                                    html.Div(
                                        dbc.Button(
                                            "Clear Country Filter",
                                            id="reset-country-btn",
                                            size="sm",
                                            color="warning",
                                            outline=True,
                                            className="mt-2",
                                            style={"display": "none"},
                                        )
                                    ),
                                ],
                            ),
                        ],
                    ),
                ],
        ),

            # RIGHT COLUMN (KPIs and Charts)
            dbc.Col(
                md=9,
                children=[
                    # SUB-ROW A: KPI Cards
                    dbc.Row(
                        className="mb-4",
                        children=[
                            # KPI 1: Total Titles
                            dbc.Col(
                                md=4,
                                children=[
                                    dbc.Card(
                                        style={
                                            "backgroundColor": COLORS["card_bg"],
                                            "borderColor": "#27272A",
                                            "borderTop": f"4px solid {COLORS['red_accent']}",
                                            "borderRadius": "12px",
                                            "height": "120px",
                                            "display": "flex",
                                            "flexDirection": "column",
                                            "justifyContent": "center",
                                            "padding": "15px",
                                        },
                                        children=[
                                            html.H6(
                                                "Total Titles",
                                                style={
                                                    "color": COLORS["muted"],
                                                    "fontSize": "13px",
                                                    "textTransform": "uppercase",
                                                    "letterSpacing": "1px",
                                                    "margin": "0",
                                                },
                                            ),
                                            html.H2(
                                                id="kpi-total-titles",
                                                children="0",
                                                style={
                                                    "fontWeight": "800",
                                                    "margin": "5px 0 0 0",
                                                },
                                            ),
                                        ],
                                    )
                                ],
                            ),
                            # KPI 2: Average Rating
                            dbc.Col(
                                md=4,
                                children=[
                                    dbc.Card(
                                        style={
                                            "backgroundColor": COLORS["card_bg"],
                                            "borderColor": "#27272A",
                                            "borderTop": f"4px solid {COLORS['cyan_accent']}",
                                            "borderRadius": "12px",
                                            "height": "120px",
                                            "display": "flex",
                                            "flexDirection": "column",
                                            "justifyContent": "center",
                                            "padding": "15px",
                                        },
                                        children=[
                                            html.H6(
                                                "Average Rating",
                                                style={
                                                    "color": COLORS["muted"],
                                                    "fontSize": "13px",
                                                    "textTransform": "uppercase",
                                                    "letterSpacing": "1px",
                                                    "margin": "0",
                                                },
                                            ),
                                            html.H2(
                                                id="kpi-avg-rating",
                                                children="0.00 ⭐",
                                                style={
                                                    "fontWeight": "800",
                                                    "margin": "5px 0 0 0",
                                                },
                                            ),
                                        ],
                                    )
                                ],
                            ),
                            # KPI 3: Prestige Score
                            dbc.Col(
                                md=4,
                                children=[
                                    dbc.Card(
                                        style={
                                            "backgroundColor": COLORS["card_bg"],
                                            "borderColor": "#27272A",
                                            "borderTop": f"4px solid {COLORS['gold_accent']}",
                                            "borderRadius": "12px",
                                            "height": "120px",
                                            "display": "flex",
                                            "flexDirection": "column",
                                            "justifyContent": "center",
                                            "padding": "15px",
                                        },
                                        children=[
                                            html.H6(
                                                "Global Prestige Score",
                                                style={
                                                    "color": COLORS["muted"],
                                                    "fontSize": "13px",
                                                    "textTransform": "uppercase",
                                                    "letterSpacing": "1px",
                                                    "margin": "0",
                                                },
                                            ),
                                            html.H2(
                                                id="kpi-awards",
                                                children="0",
                                                style={
                                                    "fontWeight": "800",
                                                    "margin": "5px 0 0 0",
                                                },
                                            ),
                                        ],
                                    )
                                ],
                            ),
                        ],
                    ),

                    # SUB-ROW B: Hero Line Chart (Full Width)
                    dbc.Row(
                        className="mb-4",
                        children=[
                            dbc.Col(
                                md=12,
                                children=[
                                    dbc.Card(
                                        style={
                                            "backgroundColor": COLORS["card_bg"],
                                            "borderColor": "#27272A",
                                            "borderRadius": "12px",
                                            "padding": "20px",
                                        },
                                        children=[
                                            html.H5(
                                                "📈 Historical Catalog Growth",
                                                className="card-title mb-3",
                                                style={
                                                    "color": COLORS["accent"],
                                                    "fontWeight": "bold",
                                                },
                                            ),
                                            dcc.Graph(id="historical-growth-chart"),
                                        ],
                                    )
                                ],
                            )
                        ],
                    ),

                    # SUB-ROW C: Comparative Charts (Side-by-Side)
                    dbc.Row(
                        className="mb-4",
                        children=[
                            # Platform Quality Comparison
                            dbc.Col(
                                md=6,
                                className="mb-3",
                                children=[
                                    dbc.Card(
                                        style={
                                            "backgroundColor": COLORS["card_bg"],
                                            "borderColor": "#27272A",
                                            "borderRadius": "12px",
                                            "padding": "20px",
                                        },
                                        children=[
                                            html.H5(
                                                "📊 Platform Quality Comparison",
                                                className="card-title mb-3",
                                                style={
                                                    "color": COLORS["accent"],
                                                    "fontWeight": "bold",
                                                },
                                            ),
                                            dcc.Graph(id="platform-quality-chart"),
                                        ],
                                    )
                                ],
                            ),
                            # Diversity Treemap
                            dbc.Col(
                                md=6,
                                className="mb-3",
                                children=[
                                    dbc.Card(
                                        style={
                                            "backgroundColor": COLORS["card_bg"],
                                            "borderColor": "#27272A",
                                            "borderRadius": "12px",
                                            "padding": "20px",
                                        },
                                        children=[
                                            html.H5(
                                                "🗺️ Platform Diversity Matrix",
                                                className="card-title mb-3",
                                                style={
                                                    "color": COLORS["accent"],
                                                    "fontWeight": "bold",
                                                },
                                            ),
                                            dcc.Graph(id="diversity-treemap"),
                                        ],
                                    )
                                ],
                            ),
                        ],
                    ),

                    # SUB-ROW D: Global Production Footprint Map
                    dbc.Row(
                        className="mb-4",
                        children=[
                            dbc.Col(
                                md=12,
                                children=[
                                    dbc.Card(
                                        style={
                                            "backgroundColor": COLORS["card_bg"],
                                            "borderColor": "#27272A",
                                            "borderRadius": "12px",
                                            "padding": "20px",
                                        },
                                        children=[
                                            html.H5(
                                                "🌐 Global Production Footprint",
                                                className="card-title mb-3",
                                                style={
                                                    "color": COLORS["accent"],
                                                    "fontWeight": "bold",
                                                },
                                            ),
                                            dcc.Graph(id="production-map"),
                                        ],
                                    )
                                ],
                            )
                        ],
                    ),

                    # SUB-ROW E: Top 10 Data Table
                    dbc.Row(
                        className="mb-4",
                        children=[
                            dbc.Col(
                                md=12,
                                children=[
                                    dbc.Card(
                                        style={
                                            "backgroundColor": COLORS["card_bg"],
                                            "borderColor": "#27272A",
                                            "borderRadius": "12px",
                                            "padding": "20px",
                                        },
                                        children=[
                                            html.H5(
                                                "🏆 Top 10 Highest-Rated Titles Matching Selection",
                                                className="card-title mb-3",
                                                style={
                                                    "color": COLORS["accent"],
                                                    "fontWeight": "bold",
                                                },
                                            ),
                                            dash_table.DataTable(
                                                id="top10-table",
                                                page_size=10,
                                                style_table={"overflowX": "auto"},
                                                style_header={
                                                    "backgroundColor": "#27272A",
                                                    "color": "#FFFFFF",
                                                    "fontWeight": "bold",
                                                    "border": "1px solid #3F3F46",
                                                },
                                                style_cell={
                                                    "backgroundColor": COLORS["card_bg"],
                                                    "color": "#FFFFFF",
                                                    "textAlign": "left",
                                                    "padding": "12px",
                                                    "fontSize": "13px",
                                                    "border": "1px solid #27272A",
                                                },
                                                style_data_conditional=[{
                                                    "if": {"row_index": "odd"},
                                                    "backgroundColor": "#1F1F23",
                                                }],
                                            ),
                                        ],
                                    )
                                ],
                            )
                        ],
                    ),
                ],
            ),
        ]),
    ],
)

def filter_data(selected_platforms, selected_genre, content_type, selected_years, clicked_country=None, min_rating=1.0):
    filtered_df = df[
        (df['Release_Year'] >= selected_years[0]) &
        (df['Release_Year'] <= selected_years[1])
    ]

    filtered_df = filtered_df[filtered_df["IMDb_Rating"] >= min_rating]

    if selected_platforms:
        filtered_df = filtered_df[filtered_df['Platform'].isin(selected_platforms)]

    if selected_genre and selected_genre != 'All':
        filtered_df = filtered_df[filtered_df['Genre'] == selected_genre]

    if content_type != 'All' and content_type:
        filtered_df = filtered_df[filtered_df['Content_Type'] == content_type]

    if clicked_country and 'Country' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['Country'] == clicked_country]

    return filtered_df

def get_clicked_country(clickData):
    if clickData and "points" in clickData:
        return clickData["points"][0].get("hovertext")
    return None

# Interactivity Callback
@app.callback(
    dash.Output("selected-country-store", "data"),
    dash.Output("active-country-text", "children"),
    dash.Output("reset-country-btn", "style"),
    dash.Input("production-map", "clickData"),
    dash.Input("reset-country-btn", "n_clicks"),
    dash.State("selected-country-store", "data"),
    prevent_initial_call=True,
)
def manage_country_state(clickData, reset_clicks, current_country):
    ctx = dash.callback_context
    if not ctx.triggered:
        return dash.no_update, dash.no_update, dash.no_update

    trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]

    # Action A: Reset button was clicked
    if trigger_id == "reset-country-btn":
        return None, "🌍 Showing Global Data", {"display": "none"}

    # Action B: Map was clicked
    if trigger_id == "production-map" and clickData:
        new_country = clickData["points"][0].get("hovertext")

        # True Toggle: If clicking the active country again, clear filter
        if new_country == current_country:
            return None, "🌍 Showing Global Data", {"display": "none"}

        # New country selected
        return (
            new_country,
            f"📍 Filtered by: {new_country}",
            {"display": "inline-block"},
        )

    return dash.no_update, dash.no_update, dash.no_update

# KPI Cards 1 & 2 + Top 10 Table Callback
@app.callback(
    dash.Output("kpi-total-titles", "children"),
    dash.Output("kpi-avg-rating", "children"),
    dash.Output("top10-table", "data"),
    dash.Output("rating-val-display", "children"),
    dash.Input("platform-dropdown", "value"),
    dash.Input("genre-dropdown", "value"),
    dash.Input("content-type-selector", "value"),
    dash.Input("year-slider", "value"),
    dash.Input("selected-country-store", "data"),
    dash.Input("rating-slider", "value")
)
def update_kpis_and_table(
    selected_platforms,
    selected_genre,
    content_type,
    selected_years,
    clicked_country,
    min_rating
):
    filtered_df = filter_data(
        selected_platforms,
        selected_genre,
        content_type,
        selected_years,
        clicked_country,
        min_rating
    )

    total_titles = f"{filtered_df.shape[0]:,}"
    avg_rating = (
        f"{filtered_df['IMDb_Rating'].mean():.2f} ⭐"
        if not filtered_df.empty
        else "N/A"
    )

    top10 = filtered_df.sort_values("IMDb_Rating", ascending=False).head(10)
    target_cols = [
        "Title",
        "Platform",
        "Content_Type",
        "Genre",
        "IMDb_Rating",
        "Release_Year",
    ]
    present_cols = [c for c in target_cols if c in top10.columns]

    val_display_str = f"{min_rating:.1f}+ ⭐"

    return total_titles, avg_rating, top10[present_cols].to_dict("records"), val_display_str
# KPI Card 3: Prestige Score Callback
@app.callback(
    dash.Output("kpi-awards", "children"),
    dash.Input("platform-dropdown", "value"),
    dash.Input("genre-dropdown", "value"),
    dash.Input("content-type-selector", "value"),
    dash.Input("year-slider", "value"),
    dash.Input("selected-country-store", "data"),
    dash.Input("rating-slider", "value")  # 👈 Added new input to prevent crashes
)
def update_kpi_prestige(
    selected_platforms, selected_genre, content_type, selected_years, clickData, min_rating
):
    filtered_df = filter_data(
        selected_platforms,
        selected_genre,
        content_type,
        selected_years,
        clickData,
        min_rating
    )
    prestige = (
        filtered_df["Awards_Won"].sum()
        if "Awards_Won" in filtered_df.columns
        else filtered_df["IMDb_Rating"].sum()
    )
    return f"{prestige:,.0f}"

# Chart 1: Platform Quality Comparison Bar Chart
@app.callback(
    dash.Output("platform-quality-chart", "figure"),
    dash.Input("platform-dropdown", "value"),
    dash.Input("genre-dropdown", "value"),
    dash.Input("content-type-selector", "value"),
    dash.Input("year-slider", "value"),
    dash.Input("selected-country-store", "data"),
    dash.Input("rating-slider", "value")
)
def update_platform_quality_chart(
    selected_platforms, selected_genre, content_type, selected_years, clickData, min_rating
):
    filtered_df = filter_data(
        selected_platforms,
        selected_genre,
        content_type,
        selected_years,
        clickData,
        min_rating
    )
    if filtered_df.empty:
        return {}

    grouped = (
        filtered_df.groupby(["Platform", "Content_Type"])["IMDb_Rating"]
        .mean()
        .reset_index()
    )

    grouped["Platform"] = grouped["Platform"].replace("Amazon Prime Video", "Prime Video")

    content_types_list = sorted(grouped["Content_Type"].unique())
    platforms = sorted(grouped["Platform"].unique())

    type_colors = {
        "Movie": COLORS["accent"],
        "Tv show": COLORS["cyan_accent"],
        "TV Show": COLORS["cyan_accent"],
    }

    traces = []
    for ct in content_types_list:
        ct_data = grouped[grouped["Content_Type"] == ct]
        ratings = []
        for p in platforms:
            row = ct_data[ct_data["Platform"] == p]["IMDb_Rating"]
            ratings.append(round(float(row.values[0]), 2) if not row.empty else 0)
        traces.append({
            "x": platforms,
            "y": ratings,
            "type": "bar",
            "name": ct,
            "marker": {"color": type_colors.get(ct, "#FFFFFF")},
            "text": [f"{v:.2f}" for v in ratings],
            "textposition": "outside",
        })

    return {
        "data": traces,
        "layout": {
            "barmode": "group",
            "paper_bgcolor": COLORS["card_bg"],
            "plot_bgcolor": COLORS["card_bg"],
            "font": {"color": COLORS["text"]},
            "xaxis": {
                "title": "Streaming Platform",
                "gridcolor": "#333333",
                "tickangle": -20
            },
            "yaxis": {
                "title": "Avg IMDb Rating",
                "gridcolor": "#333333",
                "range": [0, 10],
                "dtick": 1
            },
            "legend": {"title": {"text": "Content Type"}},
            "hovermode": "x unified",
            "height": 380,
            "margin": {"t": 30, "b": 80, "l": 120, "r": 20},
        }
    }

# Chart 2: Historical Catalog Growth Hero Line Chart
@app.callback(
    dash.Output("historical-growth-chart", "figure"),
    dash.Input("platform-dropdown", "value"),
    dash.Input("genre-dropdown", "value"),
    dash.Input("content-type-selector", "value"),
    dash.Input("year-slider", "value"),
    dash.Input("selected-country-store", "data"),
    dash.Input("rating-slider", "value")  # 👈 Added new input to prevent crashes
)
def update_growth_chart(
    selected_platforms, selected_genre, content_type, selected_years, clickData, min_rating
):
    filtered_df = filter_data(
        selected_platforms,
        selected_genre,
        content_type,
        selected_years,
        clickData,
        min_rating
    )
    if filtered_df.empty:
        return {}

    yearly_counts = (
        filtered_df.groupby(["Release_Year", "Platform"])
        .size()
        .reset_index(name="Title_Count")
    )
    platforms = (
        sorted(filtered_df["Platform"].unique())
        if selected_platforms is None
        else selected_platforms
    )
    full_index = pd.MultiIndex.from_product(
        [range(selected_years[0], selected_years[1] + 1), platforms],
        names=["Release_Year", "Platform"],
    )
    yearly_counts = (
        yearly_counts.set_index(["Release_Year", "Platform"])
        .reindex(full_index, fill_value=0)
        .reset_index()
    )

    traces = []
    for platform in yearly_counts["Platform"].unique():
        platform_data = yearly_counts[yearly_counts["Platform"] == platform]
        traces.append({
            "x": platform_data["Release_Year"].tolist(),
            "y": platform_data["Title_Count"].tolist(),
            "type": "scatter",
            "mode": "lines+markers",
            "name": platform,
        })

    return {
        "data": traces,
        "layout": {
            "paper_bgcolor": COLORS["card_bg"],
            "plot_bgcolor": COLORS["card_bg"],
            "font": {"color": COLORS["text"]},
            "xaxis": {
                "title": "Release Year",
                "gridcolor": "#333333",
                "dtick": 1 if selected_years[1] - selected_years[0] <= 10 else 5,
            },
            "yaxis": {
                "title": "Number of Titles",
                "gridcolor": "#333333",
                "rangemode": "tozero",
            },
            "legend": {"title": {"text": "Streaming Platform"}},
            "hovermode": "x unified",
            "height": 480,
        },
    }

# Chart 3: Platform Diversity Matrix Treemap
@app.callback(
    dash.Output("diversity-treemap", "figure"),
    dash.Input("platform-dropdown", "value"),
    dash.Input("genre-dropdown", "value"),
    dash.Input("content-type-selector", "value"),
    dash.Input("year-slider", "value"),
    dash.Input("selected-country-store", "data"),
    dash.Input("rating-slider", "value")
)
def update_treemap(
    selected_platforms, selected_genre, content_type, selected_years, clickData, min_rating
):
    filtered_df = filter_data(
        selected_platforms,
        selected_genre,
        content_type,
        selected_years,
        clickData,
        min_rating
    )
    if filtered_df.empty:
        return {}

    tree_data = (
        filtered_df.groupby(["Platform", "Content_Type", "Genre"])
        .agg(Titles=("Title", "size"), Avg_Rating=("IMDb_Rating", "mean"))
        .reset_index()
    )
    fig = px.treemap(
        tree_data,
        path=["Platform", "Content_Type", "Genre"],
        values="Titles",
        color="Avg_Rating",
        color_continuous_scale="Purples",
    )
    fig.update_layout(
        paper_bgcolor=COLORS["card_bg"],
        font={"color": COLORS["text"]},
        margin={"t": 10, "l": 5, "r": 5, "b": 5},
        height=380,
    )
    return fig

# Chart 4: Global Production Footprint Map
COUNTRY_ISO = {
    "Argentina": "ARG",
    "Australia": "AUS",
    "Brazil": "BRA",
    "Canada": "CAN",
    "China": "CHN",
    "Denmark": "DNK",
    "Egypt": "EGY",
    "France": "FRA",
    "Germany": "DEU",
    "India": "IND",
    "Indonesia": "IDN",
    "Israel": "ISR",
    "Italy": "ITA",
    "Japan": "JPN",
    "Mexico": "MEX",
    "Nigeria": "NGA",
    "Philippines": "PHL",
    "South Korea": "KOR",
    "Spain": "ESP",
    "Sweden": "SWE",
    "Thailand": "THA",
    "Turkey": "TUR",
    "United Kingdom": "GBR",
    "United States": "USA",
}

@app.callback(
    dash.Output("production-map", "figure"),
    dash.Input("platform-dropdown", "value"),
    dash.Input("genre-dropdown", "value"),
    dash.Input("content-type-selector", "value"),
    dash.Input("year-slider", "value"),
    dash.Input("rating-slider", "value")  # 👈 Added new input to prevent crashes
)
def update_map(selected_platforms, selected_genre, content_type, selected_years, min_rating):
    filtered_df = filter_data(
        selected_platforms, selected_genre, content_type, selected_years, min_rating=min_rating
    )
    country_col = (
        "Country"
        if "Country" in filtered_df.columns
        else ("Country" if "Country" in df.columns else None)
    )
    if not country_col or filtered_df.empty:
        return {}

    country_data = (
        filtered_df.groupby(country_col)
        .agg(Titles=("Title", "size"), Avg_Rating=("IMDb_Rating", "mean"))
        .reset_index()
    )
    country_data = country_data.rename(columns={country_col: "Country"})
    country_data["ISO"] = country_data["Country"].map(COUNTRY_ISO)
    country_data["Log_Titles"] = np.log10(country_data["Titles"])

    fig = px.choropleth(
        country_data,
        locations="ISO",
        color="Log_Titles",
        hover_name="Country",
        hover_data={
            "Titles": True,
            "Avg_Rating": ":.2f",
            "Log_Titles": False,
            "ISO": False,
        },
        color_continuous_scale="Purples",
    )

    fig.update_layout(
        paper_bgcolor=COLORS["card_bg"],
        font={"color": COLORS["text"]},
        geo={
            "bgcolor": COLORS["card_bg"],
            "showframe": False,
            "landcolor": "#27272A",
            "showcountries": True,
            "countrycolor": "#3F3F46",
            "projection": {"type": "natural earth"},
        },
        coloraxis_colorbar={
            "title": {
                "text": "<b>Titles Produced</b>",
                "side": "top",
                "font": {"size": 12, "color": COLORS["text"]},
            },
            "tickvals": [1.0, 2.0, 3.0, 3.75],
            "ticktext": ["10", "100", "1,000", "5,000+"],
            "thickness": 12,
            "len": 0.75,
            "tickfont": {"color": COLORS["muted"], "size": 11},
        },
        margin={"t": 20, "l": 0, "r": 0, "b": 0},
        height=420,
    )
    return fig

if __name__ == "__main__":
    app.run(debug=True, port=8052)