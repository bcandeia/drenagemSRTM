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
| 0. Preparação do DEM | `rasterio.mask` + recorte municipal + máscara do mar | *(o script do ArcPy não faz esta etapa — ver nota abaixo)* |
| 1. Preenchimento de depressões | `fill_pits` + `fill_depressions` + `resolve_flats` | `Fill` |
| 2. Direção de fluxo (D8) | `flowdir` | `FlowDirection` |
| 3. Fluxo acumulado | `accumulation` | `FlowAccumulation` |
| 4. Limiar condicional | `acc > 150` | `Con (VALUE > 150)` |
| 5. Raster para vetor | `extract_river_network` | `StreamToFeature` |

### Nota metodológica — preparação do DEM (recorte e máscara do mar)

No SRTM, o oceano tem elevação 0 — não é NoData — e superfícies de água planas
(mar, lagoas) entram no modelo como terreno plano
([USGS, SRTM Water Body Data](https://www.usgs.gov/centers/eros/science/usgs-eros-archive-digital-elevation-shuttle-radar-topography-mission-water-body)).
No caso de Florianópolis (uma ilha), se essas células entram no cálculo, o D8
roteia o fluxo para elas e a rede sai com listras paralelas, verticais ou
diagonais.

Por isso este script prepara o DEM antes do pipeline: recorta ao perímetro
municipal (shapefile do IBGE) e marca como NoData as células com elevação
menor ou igual a zero.

Duas observações:

- A regra "elevação ≤ 0" é uma aproximação. O mais adequado é uma máscara de
  água (como a do SRTM Water Body Data), porque terra afastada da costa pode ter
  valores negativos no SRTM.
- O script do ArcPy deste repositório lê o SRTM original, sem essa preparação.
  Para comparar as ferramentas com a mesma entrada, o fluxo do ArcPy foi rodado
  também sobre este DEM preparado; veja a seção "Comparação das duas redes" no
  [README raiz](../README.md) e a pasta [`../comparacao`](../comparacao).

## Resultado

O shapefile de saída (`rede_drenagem_pysheds.shp`) é salvo em `saida/`,
criada automaticamente na primeira execução.

---

⬅️ [Voltar para a visão geral do projeto](../README.md)
