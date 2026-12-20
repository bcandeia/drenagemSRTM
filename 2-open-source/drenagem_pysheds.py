# -*- coding: utf-8 -*-
"""
Script: drenagem_pysheds.py
Descrição: Gera rede de drenagem a partir de um DEM usando PySheds (open-source).
Autor: @bcandeia
Requer: Python 3.12 + venv-pysheds (pysheds, rasterio, numpy==1.26.4, pyshp, pyproj, shapely)

Pipeline (equivalente ao drenagem_arcpy.py):
    Recorte ao perímetro municipal →
    Fill pits → Fill depressions → Resolve flats →
    Flow Direction (D8) → Flow Accumulation →
    Limiar (> 150 células) → Vetor (GeoJSON → shapefile)

Pré-requisito do ambiente:
    cd 2-open-source
    py -3.12 -m venv venv-pysheds
    venv-pysheds\\Scripts\\pip install pysheds rasterio "numpy==1.26.4" pyshp pyproj shapely

Nota metodológica — Preparação do DEM (recorte e máscara do mar):
    No SRTM o oceano tem elevação 0 (não é NoData), e superfícies de água
    planas (mar, lagoas) entram no modelo como terreno plano. Se essas células
    entram no cálculo, o D8 roteia o fluxo para elas e a rede sai com listras
    paralelas, verticais ou diagonais. Por isso o DEM é preparado antes do
    pipeline: recortado ao perímetro municipal (IBGE 2023,
    SC_Municipios_2023.shp) e com as células de elevação <= 0 marcadas como
    NoData.
    A regra "<= 0" é uma aproximação; o mais adequado é uma máscara de água
    (como a do SRTM Water Body Data).
    O drenagem_arcpy.py do repositório lê o SRTM original, sem essa
    preparação. Para comparar as duas ferramentas com a mesma entrada, veja a
    pasta comparacao/ e a seção "Comparação das duas redes" do README raiz.
"""

import glob
import os
from pathlib import Path

import numpy as np
import rasterio
import rasterio.mask
import shapefile
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pysheds.grid import Grid

# ------------------------------------------------------------------
# Configurações
_RAIZ = Path(__file__).parent.parent

DEM_ENTRADA            = str(_RAIZ / "dados" / "entrada" / "srtm.tif")
SHP_MUNICIPIOS         = str(_RAIZ / "dados" / "entrada" / "SC_Municipios_2023" / "SC_Municipios_2023.shp")
NOME_MUNICIPIO         = "Florianópolis"
PASTA_SAIDA            = str(Path(__file__).parent / "saida")
LIMIAR_FLUXO_ACUMULADO = 150
ARQUIVO_SAIDA          = os.path.join(PASTA_SAIDA, "rede_drenagem_pysheds")
NODATA_VAL             = -9999.0

os.makedirs(PASTA_SAIDA, exist_ok=True)


def obter_geometria_municipio(shp_path: str, nome: str, crs_destino: str):
    """Lê o shapefile de municípios (SIRGAS 2000) e reprojecta para o CRS do raster."""
    with shapefile.Reader(shp_path, encoding="utf-8") as sf:
        campos = [f[0] for f in sf.fields[1:]]
        idx_nome = campos.index("NM_MUN")
        for sr in sf.shapeRecords():
            if sr.record[idx_nome].upper() == nome.upper():
                geom = shape(sr.shape.__geo_interface__)
                transformer = Transformer.from_crs("EPSG:4674", crs_destino, always_xy=True)
                return shp_transform(transformer.transform, geom)
    raise ValueError(f"Município '{nome}' não encontrado no shapefile.")


def preparar_dem(dem_entrada: str, pasta_saida: str, shp_municipios: str, nome_municipio: str) -> str:
    """Recorta o DEM ao perímetro municipal e marca oceano como NoData.

    Necessário porque o oceano tem elevação 0 no SRTM e atrairia todo o fluxo
    (ver nota metodológica no cabeçalho do script).
    """
    dem_preparado = os.path.join(pasta_saida, "dem_preparado_pysheds.tif")

    with rasterio.open(dem_entrada) as src:
        crs_wkt = src.crs.to_wkt()

    geom = obter_geometria_municipio(shp_municipios, nome_municipio, crs_wkt)
    print(f"Geometria de '{nome_municipio}' reprojetada para o CRS do raster.")

    with rasterio.open(dem_entrada) as src:
        dados_recortados, transform = rasterio.mask.mask(
            src, [geom], crop=True, nodata=NODATA_VAL
        )
        dados = dados_recortados[0].astype("float32")
        profile = src.profile.copy()

        # Pixels de oceano têm elevação 0 real no SRTM — também marcados como NoData
        dados[(dados != NODATA_VAL) & (dados <= 0)] = NODATA_VAL

        profile.update(
            dtype="float32",
            nodata=NODATA_VAL,
            transform=transform,
            width=dados.shape[1],
            height=dados.shape[0],
        )
        with rasterio.open(dem_preparado, "w", **profile) as dst:
            dst.write(dados, 1)

    n_validos = int((dados != NODATA_VAL).sum())
    print(f"Pré-processamento concluído. {n_validos:,} pixels válidos (terra).")
    return dem_preparado


def extrair_rede_drenagem(
    dem_entrada: str = DEM_ENTRADA,
    pasta_saida: str = PASTA_SAIDA,
    limiar: int = LIMIAR_FLUXO_ACUMULADO,
    arquivo_saida: str = ARQUIVO_SAIDA,
) -> None:

    # Pré-processamento
    dem_processado = preparar_dem(dem_entrada, pasta_saida, SHP_MUNICIPIOS, NOME_MUNICIPIO)

    # Passo 1: Fill
    print("Carregando DEM e preenchendo depressões...")
    grid = Grid.from_raster(dem_processado)
    dem = grid.read_raster(dem_processado)
    # nodata_in passado explicitamente: PySheds não propaga a máscara NoData
    # automaticamente entre operações — sem isso, células -9999 são tratadas
    # como elevação válida muito baixa e geram artefatos nos passos seguintes.
    pit_filled = grid.fill_pits(dem, nodata_in=NODATA_VAL)
    flooded    = grid.fill_depressions(pit_filled, nodata_in=NODATA_VAL)
    inflated   = grid.resolve_flats(flooded, nodata_in=NODATA_VAL)
    print("Fill concluído.")

    # Passo 2: Flow Direction (D8)
    print("Calculando direção de fluxo (D8)...")
    fdir = grid.flowdir(inflated, nodata_in=NODATA_VAL, nodata_out=0)

    # Passo 3: Flow Accumulation
    print("Calculando acumulação de fluxo...")
    acc = grid.accumulation(fdir, nodata_in=0)
    print(f"Acumulação máxima: {acc.max():,.0f} células")

    # Passo 4: Extração da rede (limiar)
    # Aplica também a máscara de terra para garantir que nenhum pixel NoData
    # entre na extração, mesmo que o acumulador tenha valor residual nesses pixels
    print(f"Extraindo rede com limiar > {limiar} células...")
    with rasterio.open(dem_processado) as src:
        terra = src.read(1) != NODATA_VAL
    branches = grid.extract_river_network(fdir, (acc > limiar) & terra)
    feicoes = branches["features"]
    print(f"Feições geradas: {len(feicoes)}")

    # Passo 5: Exportar para shapefile
    print("Exportando shapefile...")
    for f in glob.glob(arquivo_saida + ".*"):
        if not f.endswith(".lock"):
            os.remove(f)
    with shapefile.Writer(arquivo_saida, shapeType=shapefile.POLYLINE) as shp:
        shp.field("FID", "N", 7, 0)
        for i, feat in enumerate(feicoes):
            coords = feat["geometry"]["coordinates"]
            parts = coords if feat["geometry"]["type"] == "MultiLineString" else [coords]
            shp.line(parts)
            shp.record(i + 1)

    with rasterio.open(dem_entrada) as src:
        prj = src.crs.to_wkt()
    with open(arquivo_saida + ".prj", "w") as f:
        f.write(prj)

    print(f"Processo concluído. Shapefile salvo em: {arquivo_saida}.shp")


if __name__ == "__main__":
    extrair_rede_drenagem()
