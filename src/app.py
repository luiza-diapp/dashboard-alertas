# -*- coding: utf-8 -*-

from __future__ import annotations

from dash import Dash, dcc, html
from dash.dependencies import Input, Output
from datetime import date

from config import CSV_PATH, REFRESH_INTERVAL_MS, LOGO_B64_TXT, FAKE_TODAY, HOST, PORT
from data import load_data, load_data_if_changed
from compute import compute_all
from figures import make_kpi


def read_logo_b64(path_txt: str) -> str:
    with open(path_txt, "r", encoding="utf-8") as f:
        b64 = f.read().replace("\n", "").replace("\r", "").strip()
    return b64.split(",")[1] if b64.startswith("data") else b64


# App
app = Dash(__name__)

app.index_string = """
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>Dashboard de Alertas</title>
        {%favicon%}
        {%css%}
        <style>
            html, body { margin: 0; padding: 0; background: #0d1b2a; }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
"""

# Header
img_base64 = read_logo_b64(LOGO_B64_TXT)
header_div = html.Div(
    style={
        "backgroundColor": "#1e293b",
        "padding": "20px 30px",
        "display": "flex",
        "alignItems": "center",
        "gap": "16px",
        "marginBottom": "30px",
        "justifyContent": "space-between",
    },
    children=[
        html.Div(
            style={"display": "flex", "alignItems": "center", "gap": "16px"},
            children=[
                html.Img(
                    src=f"data:image/png;base64,{img_base64}",
                    alt="Logo AI HUB",
                    style={"width": "84px", "height": "84px", "objectFit": "contain"},
                ),
                html.Div("AI HUB", style={"fontSize": "2rem", "fontWeight": "bold", "color": "white", "lineHeight": "1"}),
            ],
        ),
        html.Div("Análise de Alertas", style={"fontSize": "2.2rem", "fontWeight": "bold", "color": "white"}),
    ],
)

# Estado inicial
_df_init = load_data(CSV_PATH)
_today = FAKE_TODAY 
_data_init = compute_all(_df_init, today=_today)

kpi1 = make_kpi("Total de alertas", int(_data_init["kpi_total"]))
kpi2 = make_kpi("Últimos alertas enviados", int(_data_init["kpi_hoje"]))
kpi3 = make_kpi("Área mais alertada", str(_data_init["kpi_area_top"]))

app.layout = html.Div(
    style={"backgroundColor": "#0d1b2a", "color": "white", "fontFamily": "Arial, sans-serif", "padding": "20px"},
    children=[
        header_div,
        dcc.Interval(id="refresh-timer", interval=REFRESH_INTERVAL_MS, n_intervals=0),
        html.Div(
            id="kpis",
            style={"display": "flex", "justifyContent": "space-between", "marginBottom": "50px", "flexWrap": "wrap"},
            children=[kpi1, kpi2, kpi3],
        ),
        html.Div(style={"display": "flex", "gap": "16px", "flexWrap": "wrap", "marginTop": "10px"}, children=[
            html.Div(dcc.Graph(id="grafico-alertas-dia", figure=_data_init["fig_alertas_dia"]), style={"flex": "1 1 480px", "minWidth": "320px"}),
            html.Div(dcc.Graph(id="grafico-alertas-area", figure=_data_init["fig_alertas_area"]), style={"flex": "1 1 480px", "minWidth": "320px"}),
        ]),
        html.Div(style={"display": "flex", "gap": "16px", "flexWrap": "wrap", "marginTop": "24px"}, children=[
            html.Div(dcc.Graph(id="grafico-alertas-semana", figure=_data_init["fig_alertas_semana"]), style={"flex": "1 1 480px", "minWidth": "320px"}),
            html.Div(dcc.Graph(id="grafico-alertas-resp", figure=_data_init["fig_alertas_resp"]), style={"flex": "1 1 480px", "minWidth": "320px"}),
        ]),
        html.Div(style={"display": "flex", "gap": "16px", "flexWrap": "wrap", "marginTop": "24px"}, children=[
            html.Div(dcc.Graph(id="grafico-nao-encontrado-dia", figure=_data_init["fig_nao_encontrado_mes"]), style={"flex": "1 1 480px", "minWidth": "320px"}),
            html.Div(dcc.Graph(id="grafico-alertas-modelo", figure=_data_init["fig_alertas_modelo"]), style={"flex": "1 1 480px", "minWidth": "320px"}),
        ]),
        html.Div(dcc.Graph(id="grafico-alertas-tcm", figure=_data_init["fig_alertas_tcm"]), style={"flex": "1 1 480px", "minWidth": "320px"}),
    ],
)


@app.callback(
    Output("grafico-alertas-dia", "figure"),
    Output("grafico-alertas-area", "figure"),
    Output("grafico-alertas-semana", "figure"),
    Output("grafico-alertas-resp", "figure"),
    Output("grafico-nao-encontrado-dia", "figure"),
    Output("grafico-alertas-modelo", "figure"),
    Output("grafico-alertas-tcm", "figure"),
    Output("kpis", "children"),
    Input("refresh-timer", "n_intervals"),
)
def refresh_dashboard(_n):
    df = load_data_if_changed(CSV_PATH)
    today = FAKE_TODAY or date.today()
    data = compute_all(df, today=today)

    kpi1 = make_kpi("Total de alertas", int(data["kpi_total"]))
    kpi2 = make_kpi("Últimos alertas enviados", int(data["kpi_hoje"]))
    kpi3 = make_kpi("Área mais alertada", str(data["kpi_area_top"]))

    return (
        data["fig_alertas_dia"],
        data["fig_alertas_area"],
        data["fig_alertas_semana"],
        data["fig_alertas_resp"],
        data["fig_nao_encontrado_mes"],
        data["fig_alertas_modelo"],
        data["fig_alertas_tcm"],
        [kpi1, kpi2, kpi3],
    )


if __name__ == "__main__":
    # Dash compatível:
    app.run(debug=False, host=HOST, port=PORT)
