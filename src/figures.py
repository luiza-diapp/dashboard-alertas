# -*- coding: utf-8 -*-
"""
Componentes visuais e helpers de figura (Plotly) + KPI.
"""

from __future__ import annotations

import plotly.express as px
from dash import html


def bar_figure(
    df,
    x,
    y,
    title,
    x_title,
    y_title,
    orientation=None,
    color_col=None,
    hover_data=None,
    x_tickangle=None,
):
    fig = px.bar(
        df,
        x=x,
        y=y,
        orientation=orientation,
        color=(color_col or y),
        color_continuous_scale="Viridis",
        title=title,
        hover_data=hover_data or {},
        labels={"Dias": "Total"},
    )
    fig.update_layout(
        plot_bgcolor="#0d1b2a",
        paper_bgcolor="#0d1b2a",
        font_color="white",
        xaxis_title=x_title,
        yaxis_title=y_title,
        margin=dict(l=20, r=20, t=60, b=75),
        title=dict(
            text=title,
            x=0.01,
            xanchor="left",
            y=0.98,
            yanchor="top",
            font=dict(size=22, color="white"),
        ),
    )
    if x_tickangle is not None:
        fig.update_layout(xaxis_tickangle=x_tickangle)
    return fig


def pie_figure(df, names, values, title):
    fig = px.pie(
        df,
        names=names,
        values=values,
        title=title,
        color=names,
        color_discrete_sequence=px.colors.sequential.Viridis,
    )
    fig.update_traces(
        textinfo="label+percent",
        hovertemplate=f"{names}: %{{label}}<br>Total: %{{value}}<br>Percentual: %{{percent}}<extra></extra>",
    )
    fig.update_layout(
        plot_bgcolor="#0d1b2a",
        paper_bgcolor="#0d1b2a",
        font_color="white",
        margin=dict(l=20, r=20, t=60, b=75),
        title=dict(
            text=title,
            x=0.01,
            xanchor="left",
            y=0.98,
            yanchor="top",
            font=dict(size=22, color="white"),
        ),
    )
    return fig


def make_kpi(title: str, value, width="30%"):
    return html.Div(
        [html.H2(title), html.P(value, style={"fontSize": "28px", "fontFamily": "Roboto Mono, monospace"})],
        style={
            "backgroundColor": "#1b263b",
            "padding": "15px",
            "borderRadius": "8px",
            "width": width,
            "textAlign": "center",
            "color": "white",
            "fontWeight": "200",
            "fontSize": "19px",
        },
    )
