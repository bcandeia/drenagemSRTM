# Abordagem 2: Open-source (WhiteboxTools)

Mesma análise da versão ArcPy ([`../1-arcgis-arcpy`](../1-arcgis-arcpy)), mas
usando apenas bibliotecas gratuitas e multiplataforma — não requer licença
ArcGIS.

## Como rodar

### 1. Instale as dependências

```bash
pip install whitebox
```

### 2. Baixe um DEM (Modelo Digital de Elevação) gratuito

Escolha uma das fontes abaixo e baixe o SRTM (ou equivalente) da sua área de
estudo:

- **USGS EarthExplorer** (SRTM 30m — requer cadastro gratuito)
  https://earthexplorer.usgs.gov/

- **Alaska Satellite Facility** (SRTM, sem necessidade de mosaico manual)
  https://search.asf.alaska.edu/

- **OpenTopography** (SRTM, ALOS, e outros DEMs)
  https://opentopography.org/

Salve o arquivo baixado como `dem.tif` nesta pasta, ou ajuste a variável
`DEM_ENTRADA` no início do script `drenagem_whitebox.py`.

### 3. Rode o script

```bash
python drenagem_whitebox.py
```

## O que o script faz

Segue a mesma sequência metodológica da versão ArcPy, publicada no SBSR 2023:

| Etapa | Função (ArcPy) | Função (WhiteboxTools) |
|---|---|---|
| 1. Preenchimento de depressões | `Fill` | `fill_depressions` |
| 2. Direção de fluxo | `FlowDirection` | `d8_pointer` |
| 3. Fluxo acumulado | `FlowAccumulation` | `d8_flow_accumulation` |
| 4. Limiar condicional | `Con` | `extract_streams` |
| 5. Raster para vetor | `StreamToFeature` | `raster_streams_to_vector` |

## Resultado

Os arquivos intermediários e o resultado final (`rede_drenagem.shp`) são
salvos na pasta `saida/`, criada automaticamente na primeira execução.

---

⬅️ [Voltar para a visão geral do projeto](../README.md)
