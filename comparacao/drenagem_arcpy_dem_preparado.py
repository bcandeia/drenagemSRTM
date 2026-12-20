# -*- coding: utf-8 -*-
"""
Teste de comparação: o MESMO fluxo do drenagem_arcpy.py (Fill -> Flow Direction ->
Flow Accumulation -> limiar > 150 -> Stream to Feature), mas lendo o MDE já preparado
pelo script do PySheds (recortado ao município, com mar e lagoas como NoData).

Serve para separar o efeito da FERRAMENTA do efeito do PRÉ-PROCESSAMENTO.
Não substitui o drenagem_arcpy.py do repositório e grava só em comparacao/saidas/.

Rodar com o Python do ArcGIS Pro (precisa da extensão Spatial Analyst):
  propy.bat drenagem_arcpy_dem_preparado.py
"""
import os
import arcpy
from arcpy import env
from arcpy.sa import *

arcpy.CheckOutExtension("spatial")
arcpy.env.overwriteOutput = True

_COMPARACAO = os.path.dirname(os.path.abspath(__file__))
_RAIZ = os.path.dirname(_COMPARACAO)

DEM_ENTRADA = os.path.join(_RAIZ, "2-open-source", "saida", "dem_preparado_pysheds.tif")
PASTA_SAIDA = os.path.join(_COMPARACAO, "saidas", "arcpy_dem_preparado")
os.makedirs(PASTA_SAIDA, exist_ok=True)

wksp = env.workspace = PASTA_SAIDA

inFill                   = os.path.join(wksp, "fill")
in_flow_direction_raster = os.path.join(wksp, "fd")
in_conditional_raster    = os.path.join(wksp, "fa")
inStreamRaster           = os.path.join(wksp, "con_final")
outStreamFeats           = os.path.join(wksp, "stream_final")

print("Entrada:", DEM_ENTRADA)

# Passo 1: Fill
outFill = Fill(DEM_ENTRADA, "")
outFill.save(inFill)

# Passo 2: Flow Direction
outFlowDirection = FlowDirection(inFill, "NORMAL", "")
outFlowDirection.save(in_flow_direction_raster)

# Passo 3: Flow Accumulation
outFlowAccumulation = FlowAccumulation(in_flow_direction_raster, "", "")
outFlowAccumulation.save(in_conditional_raster)

# Passo 4: Condicional (limiar > 150 células)
outCon = Con(in_conditional_raster, "1", "", "VALUE > 150")
outCon.save(inStreamRaster)

# Passo 5: Stream to Feature
StreamToFeature(
    inStreamRaster,
    in_flow_direction_raster,
    outStreamFeats,
    "NO_SIMPLIFY"
)

print("Processo concluído. Shapefile salvo em:", outStreamFeats)
