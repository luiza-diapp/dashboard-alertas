# Dashboard de Alertas de Incidentes

## Visão geral
Este projeto é um **dashboard web** (Dash + Plotly) para **visualizar alertas de incidentes** relacionados a **modelos já fabricados** dentro de uma empresa. O objetivo é facilitar a leitura do cenário operacional por meio de **KPIs** e **gráficos** que mostram volume, distribuição e recorrência dos alertas.

> **Observação sobre dados**: os dados presentes neste repositório foram **anonimizados/modificados** para permitir versionamento público, pois o dataset original contém informações internas e sensíveis.

---

## Contexto (o que esses dados representam)
Os registros representam incidentes de produtos observados no campo (ex.: lojas) e classificados internamente. Cada incidente se relaciona a uma **área** específica da empresa e a um **modelo**, permitindo identificar padrões como:

- dias com maior volume de alertas de indicidentes
- áreas responsáveis por cada tipo de indicente 
- responsáveis (anonimizados) com maior concentração de alertas
- modelos em que mais ocorre incidente
- data de fabricação que gerou mais incidentes 

---

## Estrutura do arquivo de dados (CSV)
O dashboard lê um arquivo CSV com as seguintes colunas:

- **INCIDENT N°**: identificador sequencial do registro no dataset
- **COMMENT.1**: código/referência do incidente
- **T0 DATE**: data associada ao evento/incidente (referência operacional)
- **AREA**: área relacionada ao incidente (ex.: `AR03`, `ENG`, etc.)
- **RESPONSAVEL**: responsável da área que está relacionada ao incidente (anonimizado)
- **TCM**: data de fabricação (ou referência de fabricação/lote), usada para análises de recorrência
- **MODELO**: modelo associado ao alerta incidente
- **DATAENVIO**: data em que o registro entrou no fluxo de alertas (base para os recortes “últimos 7 dias”)

> Em alguns casos pode aparecer **“Não encontrado”** (para simular situações em que o dado não foi identificado no processo).

---

## O que o dashboard mostra

### KPIs (topo)
- **Total de alertas**: quantidade total de registros no CSV
- **Últimos alertas enviados**: quantidade de alertas no “dia atual” (real ou configurado)
- **Área mais alertada**: área com maior volume (ignorando “Não encontrado”)

### Gráficos
- **Alertas por Dia (últimos 7 dias)**: volume diário recente, útil para enxergar picos
- **Alertas por Semana**: visão agregada por semana para acompanhar tendência
- **Alertas por Área (últimos 7 dias)**: identifica áreas mais impactadas no curto prazo
- **Alertas por Responsável (últimos 7 dias)**: distribuição de alertas por responsáveis (anonimizados)
- **“Não encontrado” por Dia (últimos 7 dias)**: indicador de qualidade/identificação do dado
- **Alertas por Modelo (últimos 7 dias)**: distribuição por modelos com recorrência recente
- **Alertas por TCM**: distribuição por data de fabricação para buscar padrões

---

## Estrutura do projeto
O código foi dividido para facilitar manutenção:

- `src/config.py` — configurações (caminhos, colunas, refresh, FAKE_TODAY)
- `src/data.py` — leitura do CSV, parsing de datas, filtros (últimos dias)
- `src/figures.py` — helpers de visualização (Plotly) e KPI
- `src/compute.py` — cálculo de KPIs e montagem das figuras
- `src/app.py` — layout do Dash, callback de atualização e execução do servidor

Arquivos de dados e recursos:
- `data/saida_*.csv` — datasets de exemplo/anonimizados
- `data/logo_hub.txt` — logo em base64
---

## Como rodar

### 1) Instalar dependências
Crie e ative um ambiente virtual (recomendado) e instale:

```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

pip install -r requirements.txt
```
### 2) Rodar o dashboard 
Rode a partir da pasta raiz do projeto:
```bash
python src/app.py
```
Acesse no navegador: *http://localhost:5003*
