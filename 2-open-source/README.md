# Abordagem 2: Open-source (PySheds)

Mesma análise da versão ArcPy ([`../1-arcgis-arcpy`](../1-arcgis-arcpy)), mas
usando apenas bibliotecas gratuitas e multiplataforma — não requer licença ArcGIS.

## Como rodar

### 1. Crie um ambiente virtual com Python 3.12

```bash
py -3.12 -m venv venv-pysheds
```

> **Por que Python 3.12?** O PySheds 0.5 depende do NumPy 1.x, que não possui
> wheel compilada para Python 3.13+. Python 3.12 é a versão estável mais recente
> compatível.

### 2. Instale as dependências

```bash
venv-pysheds\Scripts\pip install pysheds rasterio "numpy==1.26.4" pyshp pyproj shapely
```

### 3. Baixe os dados de entrada

Coloque em `dados/entrada/` (ver [README raiz](../README.md) para as fontes):

- `srtm.tif` — DEM SRTM 30m da área de estudo
- `SC_Municipios_2023/` — shapefile de municípios de SC (IBGE 2023)

### 4. Rode o script

```bash
venv-pysheds\Scripts\python drenagem_pysheds.py
```

## O que o script faz

| Etapa | Função PySheds | Equivalente ArcPy |
|---|---|---|
| 0. Pré-processamento | `rasterio.mask` + recorte municipal | *(implícito — ver nota abaixo)* |
| 1. Preenchimento de depressões | `fill_pits` + `fill_depressions` + `resolve_flats` | `Fill` |
| 2. Direção de fluxo (D8) | `flowdir` | `FlowDirection` |
| 3. Fluxo acumulado | `accumulation` | `FlowAccumulation` |
| 4. Limiar condicional | `acc > 150` | `Con (VALUE > 150)` |
| 5. Raster para vetor | `extract_river_network` | `StreamToFeature` |

### Nota metodológica — por que há um pré-processamento aqui e não no ArcPy

O ArcPy ignora células NoData nativamente em todos os passos do pipeline
hidrológico (Fill, FlowDirection, FlowAccumulation). Isso significa que,
ao processar o SRTM de Florianópolis, o ArcPy descarta automaticamente os
pixels de oceano (elevação 0) e os pixels fora do extent, sem gerar fluxo
artificial para essas regiões.

O PySheds não tem esse comportamento implícito: durante `fill_pits` e
`fill_depressions`, células com valor NoData são tratadas como elevação
válida. No caso de Florianópolis (uma ilha), os pixels de oceano têm
elevação 0 real no SRTM — não são NoData — e o D8 roteia todo o fluxo
para eles, gerando artefatos diagonais graves no resultado vetorial.

A solução é recortar o DEM ao perímetro municipal antes do processamento,
usando o shapefile do IBGE, e marcar os pixels de oceano remanescentes como
NoData. Esse passo explícito é o equivalente do que o ArcPy faz implicitamente,
garantindo que ambos os scripts partam do mesmo dado efetivo.

## Resultado

O shapefile de saída (`rede_drenagem_pysheds.shp`) é salvo em `saida/`,
criada automaticamente na primeira execução.

---

⬅️ [Voltar para a visão geral do projeto](../README.md)
