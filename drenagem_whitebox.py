# -*- coding: utf-8 -*-
"""
Script: drenagem_whitebox.py
Descrição: Extrai a rede de drenagem a partir de um DEM (SRTM ou similar),
           usando a biblioteca open-source WhiteboxTools — equivalente
           open-source da versão em ArcPy (veja ../1-arcgis-arcpy).

Sequência de análise (mesma lógica hidrológica da versão ArcPy):
    1. Fill            -> preenche depressões espúrias do DEM
    2. Flow Direction   -> direção de escoamento (D8)
    3. Flow Accumulation -> fluxo acumulado em cada célula
    4. Limiar           -> define o que é canal (fluxo acumulado > limiar)
    5. Raster to Vector  -> converte os canais de raster para shapefile

Autor: @bcandeia

Como usar:
1. Instale as dependências:
   pip install whitebox

2. Baixe um DEM (Modelo Digital de Elevação) gratuito da sua área de estudo.
   Fontes recomendadas:
   - USGS EarthExplorer (SRTM 30m, requer cadastro gratuito):
     https://earthexplorer.usgs.gov/
   - Alaska Satellite Facility (SRTM, sem necessidade de mosaico manual):
     https://search.asf.alaska.edu/
   - OpenTopography (SRTM, ALOS, entre outros):
     https://opentopography.org/

   Salve o arquivo baixado como "dem.tif" na mesma pasta deste script,
   ou ajuste a variável DEM_ENTRADA abaixo.

3. Rode o script:
   python drenagem_whitebox.py

Os arquivos intermediários e o resultado final (rede de drenagem em vetor)
são salvos na pasta "saida/".
"""

import os
from pathlib import Path

from whitebox import WhiteboxTools

# --- Configurações ---------------------------------------------------------

DEM_ENTRADA = "dem.tif"           # ajuste para o caminho do seu DEM
PASTA_SAIDA = "saida"             # pasta onde os resultados serão salvos
LIMIAR_FLUXO_ACUMULADO = 150      # células; mesmo limiar usado na versão ArcPy

# -----------------------------------------------------------------------------


def extrair_rede_drenagem(
    dem_entrada: str = DEM_ENTRADA,
    pasta_saida: str = PASTA_SAIDA,
    limiar: int = LIMIAR_FLUXO_ACUMULADO,
) -> None:
    """Extrai a rede de drenagem de um DEM, seguindo a mesma sequência
    metodológica da versão ArcPy: fill, flow direction, flow accumulation,
    limiar condicional e conversão raster -> vetor.
    """
    if not os.path.exists(dem_entrada):
        raise FileNotFoundError(
            f"DEM não encontrado em '{dem_entrada}'. Baixe um SRTM gratuito "
            "(veja instruções no topo deste script) e ajuste DEM_ENTRADA."
        )

    Path(pasta_saida).mkdir(exist_ok=True)

    wbt = WhiteboxTools()
    wbt.set_working_dir(os.getcwd())
    wbt.verbose = True

    caminho_fill = os.path.join(pasta_saida, "dem_fill.tif")
    caminho_flow_dir = os.path.join(pasta_saida, "flow_direction.tif")
    caminho_flow_acc = os.path.join(pasta_saida, "flow_accumulation.tif")
    caminho_streams_raster = os.path.join(pasta_saida, "streams.tif")
    caminho_streams_vetor = os.path.join(pasta_saida, "rede_drenagem.shp")

    # 1. Fill — preenche depressões espúrias do DEM
    wbt.fill_depressions(dem_entrada, caminho_fill)

    # 2. Flow Direction — direção de escoamento (D8)
    wbt.d8_pointer(caminho_fill, caminho_flow_dir)

    # 3. Flow Accumulation — fluxo acumulado
    wbt.d8_flow_accumulation(caminho_fill, caminho_flow_acc)

    # 4. Limiar — define os canais (equivalente ao "Con" do ArcPy)
    wbt.extract_streams(caminho_flow_acc, caminho_streams_raster, threshold=limiar)

    # 5. Raster to Vector — converte a rede de canais para shapefile
    wbt.raster_streams_to_vector(
        caminho_streams_raster, caminho_flow_dir, caminho_streams_vetor
    )

    print(f"Processo concluído. Rede de drenagem salva em: {caminho_streams_vetor}")


if __name__ == "__main__":
    extrair_rede_drenagem()
