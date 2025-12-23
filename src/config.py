# -*- coding: utf-8 -*-
"""
Configurações do Dashboard de Alertas.
"""

from __future__ import annotations

import os
from datetime import date
from pathlib import Path

BASE_DIR: Path = Path(__file__).resolve().parent
PROJECT_DIR: Path = BASE_DIR.parent
DATA_DIR: Path = PROJECT_DIR / "data"

# Caminhos dos arquivos
CSV_PATH: str = str(DATA_DIR / "saida_500.csv")   
LOGO_B64_TXT: str = str(DATA_DIR / "logo_hub.txt")


# Nomes das colunas no CSV
DATE_COL   = "DATAENVIO"
AREA_COL   = "AREA"
RESP_COL   = "RESPONSAVEL"
TCM_COL    = "TCM"
MODELO_COL = "MODELO"

# Exemplo: FAKE_TODAY = date(2025, 10, 2)
FAKE_TODAY = date(2025, 10, 2)

# Atualização automática (ms). Ex.: 4 horas = 4 * 60 * 60 * 1000
REFRESH_INTERVAL_MS: int = 4 * 60 * 60 * 1000

# Host/porta do servidor
HOST: str = "0.0.0.0"
PORT: int = 5003
