# -*- coding: utf-8 -*-
"""
Lógica de negócio do dashboard:
- calcula KPIs
- monta todas as figuras a partir do DataFrame
"""

from __future__ import annotations

import pandas as pd
from datetime import date, datetime
from typing import Optional

from config import AREA_COL, RESP_COL, MODELO_COL
from data import filter_last_days
from figures import bar_figure, pie_figure


def compute_all(df: pd.DataFrame, today: Optional[date] = None) -> dict:
    # "Hoje" (real ou fake)
    today = today or date.today()

    def get_weekday_name(series_dt: pd.Series) -> pd.Series:
        try:
            return series_dt.dt.day_name(locale="pt_BR")
        except Exception:
            return series_dt.dt.day_name()

    def build_daily_alerts(df_base: pd.DataFrame):
        daily_raw = (
            df_base.assign(Data=df_base["DATAENVIO_datetime"].dt.normalize())
                  .groupby("Data").size().reset_index(name="Dias").sort_values("Data")
        )
        daily = daily_raw[daily_raw["Data"].dt.weekday != 6].copy()  # exclui domingo
        daily["Data_str"] = daily["Data"].dt.strftime("%d/%m/%Y")
        daily["Weekday"] = get_weekday_name(daily["Data"])

        fig = bar_figure(
            daily,
            x="Data_str",
            y="Dias",
            title="Alertas por Dia - últimos 7 dias",
            x_title="Data",
            y_title="Qtd. de alertas",
            hover_data={"Data_str": True, "Dias": True, "Weekday": True},
        )
        fig.update_xaxes(
            type="category",
            categoryorder="array",
            categoryarray=daily["Data_str"].tolist(),
            tickangle=0,
        )
        return fig

    def build_weekly_alerts(df_full: pd.DataFrame):
        weekly = (
            df_full.dropna(subset=["DATAENVIO_datetime"])
                  .groupby(pd.Grouper(key="DATAENVIO_datetime", freq="W-MON"))
                  .size().reset_index(name="Total")
                  .sort_values("DATAENVIO_datetime")
        )
        weekly["Label"] = "W" + weekly["DATAENVIO_datetime"].dt.isocalendar().week.astype(str)
        fig = bar_figure(
            weekly,
            x="Label",
            y="Total",
            title="Alertas por Semana",
            x_title="Semana",
            y_title="Qtd. de alertas",
            hover_data={"Label": True, "Total": True},
        )
        fig.update_xaxes(tickangle=0, tickmode="linear")
        return fig

    def build_area_7d(df_last7: pd.DataFrame):
        area_7d = df_last7[df_last7[AREA_COL] != "Não encontrado"]
        area_counts = (
            area_7d.groupby(AREA_COL).size().reset_index(name="Total")
                   .sort_values("Total", ascending=True)
        )
        return bar_figure(
            area_counts,
            x="Total",
            y=AREA_COL,
            orientation="h",
            title="Total de Alertas por Área - últimos 7 dias",
            x_title="Qtd. de alertas",
            y_title="Área",
            color_col="Total",
            hover_data={AREA_COL: True, "Total": True},
        )

    def build_resp_7d(df_last7: pd.DataFrame):
        resp_7d = df_last7[df_last7[RESP_COL] != "Não encontrado"]
        resp_counts = (
            resp_7d.groupby(RESP_COL).size().reset_index(name="Total")
                   .sort_values("Total", ascending=False)
        )
        return bar_figure(
            resp_counts,
            x=RESP_COL,
            y="Total",
            title="Total de Alertas por Responsável - últimos 7 dias",
            x_title="Responsável",
            y_title="Qtd. de alertas",
            color_col="Total",
            hover_data={RESP_COL: True, "Total": True},
        )

    def build_notfound_daily(df_last7: pd.DataFrame):
        mask_ne = (
            df_last7[AREA_COL]
            .astype(str).str.strip().str.casefold()
            .eq("não encontrado".casefold())
        )
        ne_daily = (
            df_last7.loc[mask_ne & df_last7["DATAENVIO_datetime"].notna(), ["DATAENVIO_datetime"]]
                   .assign(Data=lambda d: d["DATAENVIO_datetime"].dt.normalize())
                   .groupby("Data").size().rename("Total_NE").reset_index()
        )
        ne_daily["Data_str"] = ne_daily["Data"].dt.strftime("%d/%m/%Y")
        ne_daily["Weekday"] = get_weekday_name(ne_daily["Data"])

        fig = bar_figure(
            ne_daily,
            x="Data_str",
            y="Total_NE",
            title="'Não encontradas' por Dia - últimos 7 dias",
            x_title="Dia",
            y_title="Qtd. ‘Não encontrado’",
            color_col="Total_NE",
            hover_data={"Data_str": True, "Total_NE": True, "Weekday": True},
        )
        fig.update_xaxes(
            type="category",
            categoryorder="array",
            categoryarray=ne_daily["Data_str"].tolist(),
            tickangle=0,
        )
        fig.update_traces(hovertemplate="Dia: %{x}<br>Total: %{y}<extra></extra>")
        return fig

    def build_tcm(df_full: pd.DataFrame):
        tcm_counts = df_full.groupby("_TCM_date").size().reset_index(name="Total").sort_values("_TCM_date")
        return bar_figure(
            tcm_counts,
            x="_TCM_date",
            y="Total",
            title="Total de Alertas por TCM",
            x_title="TCM (data de fabricação)",
            y_title="Qtd. de alertas",
            color_col="Total",
            hover_data={"_TCM_date": True, "Total": True},
        )

    def build_modelo_pie(df_last7: pd.DataFrame):
        modelo_7d = df_last7[df_last7[MODELO_COL] != "Não encontrado"]
        modelo_counts = (
            modelo_7d.groupby(MODELO_COL).size().reset_index(name="Total")
                     .sort_values("Total", ascending=True)
        )
        return pie_figure(
            modelo_counts,
            names=MODELO_COL,
            values="Total",
            title="Total de Alertas por Modelo - últimos 7 dias",
        )

    # KPIs
    total_alertas = int(len(df))
    enviados_hoje = int((df["DATAENVIO_datetime"].dt.date == today).sum()) if "DATAENVIO_datetime" in df else 0
    areas_validas = df[df[AREA_COL] != "Não encontrado"][AREA_COL] if AREA_COL in df else pd.Series(dtype=str)
    area_top = (areas_validas.value_counts(dropna=False).index[0] if not areas_validas.empty else "—")

    # Recorte 7 dias
    df_last7 = filter_last_days(df, days=7, col="DATAENVIO_datetime", today=today)

    # Figuras
    return {
        "kpi_total": total_alertas,
        "kpi_hoje": enviados_hoje,
        "kpi_area_top": area_top,
        "fig_alertas_dia": build_daily_alerts(df_last7),
        "fig_alertas_semana": build_weekly_alerts(df),
        "fig_alertas_area": build_area_7d(df_last7),
        "fig_alertas_resp": build_resp_7d(df_last7),
        "fig_nao_encontrado_mes": build_notfound_daily(df_last7),
        "fig_alertas_tcm": build_tcm(df),
        "fig_alertas_modelo": build_modelo_pie(df_last7),
    }
