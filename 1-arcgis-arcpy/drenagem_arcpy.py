# -*- coding: utf-8 -*-
"""
Script: drenagem_arcpy.py
Descrição: Gera rede de drenagem a partir de um DEM usando ArcPy.
Autor: @bcandeia e @nathaliaolisil
Como usar:
1. Garanta que o Spatial Analyst esteja habilitado na licença.
2. Ajuste DEM_ENTRADA se quiser usar outro raster de entrada.
"""

import os
import arcpy
from arcpy import env
from arcpy.sa import *

arcpy.CheckOutExtension("spatial")
arcpy.env.overwriteOutput = True

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEM_ENTRADA = os.path.join(_RAIZ, "dados", "entrada", "srtm.tif")
PASTA_SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saida")
os.makedirs(PASTA_SAIDA, exist_ok=True)

wksp = env.workspace = PASTA_SAIDA

inFill                   = os.path.join(wksp, "fill")
in_flow_direction_raster = os.path.join(wksp, "fd")
in_conditional_raster    = os.path.join(wksp, "fa")
inStreamRaster           = os.path.join(wksp, "con_final")
outStreamFeats           = os.path.join(wksp, "stream_final")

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
