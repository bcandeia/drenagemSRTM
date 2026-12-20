# -*- coding: utf-8 -*-
"""
Compara as redes de drenagem geradas pelo ArcPy e pelo PySheds (mesmo SRTM,
mesmo limiar de 150 células) pelo método do buffer.

Só lê os arquivos de dados/resultados/ e dados/entrada/; não altera nenhum.

Método
  1. As duas redes são amostradas em pontos a cada ~10 m ao longo das linhas,
     cada ponto com o comprimento que representa (peso).
  2. Para cada ponto, mede-se a distância até a linha mais próxima da OUTRA rede.
  3. Com uma tolerância t (30, 60 e 90 m = 1, 2 e 3 pixels do SRTM):
       completude = parte do comprimento do ArcPy que está a até t do PySheds
       correção   = parte do comprimento do PySheds que está a até t do ArcPy
       qualidade  = 1 / (1/completude + 1/correção - 1)   (Heipke et al., 1997)
  4. Cada ponto também é classificado como terra firme do município
     (dentro do polígono do IBGE e com elevação > 0 no SRTM) ou não, para
     separar o que diverge em terra do que diverge no oceano.

Rodar com o ambiente do projeto (tem rasterio e pyshp):
  2-open-source\\venv-pysheds\\Scripts\\python.exe comparacao\\comparar_redes.py

Saídas (em comparacao/):
  resultado_comparacao.csv   métricas por domínio e tolerância
  saidas/pontos.csv          pontos classificados (usados pela figura)
"""
import csv
from pathlib import Path

import numpy as np
import rasterio
import shapefile  # pyshp
import shapely
from pyproj import CRS, Transformer
from rasterio.transform import rowcol
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from shapely.strtree import STRtree

RAIZ = Path(__file__).resolve().parent.parent
SHP_ARCPY = RAIZ / "dados" / "resultados" / "arcpy" / "stream_final.shp"
SHP_PYSHEDS = RAIZ / "dados" / "resultados" / "pysheds" / "rede_drenagem_pysheds.shp"
DEM = RAIZ / "dados" / "entrada" / "srtm.tif"
MUNICIPIOS = RAIZ / "dados" / "entrada" / "SC_Municipios_2023" / "SC_Municipios_2023.shp"
NOME_MUNICIPIO = "Florianópolis"
PASSO_M = 10.0
TOLERANCIAS = [30, 60, 90]

PASTA = Path(__file__).resolve().parent
(PASTA / "saidas").mkdir(exist_ok=True)


def ler_linhas(shp):
    with shapefile.Reader(str(shp)) as sf:
        return [shape(s.__geo_interface__) for s in sf.shapes()]


def ler_crs(shp):
    return CRS.from_wkt(Path(shp).with_suffix(".prj").read_text())


def mesmo_sistema(a, b):
    """Dois CRS são tratados como iguais se não deslocam um ponto de referência."""
    x, y = Transformer.from_crs(a, b, always_xy=True).transform(750000.0, 6940000.0)
    return abs(x - 750000.0) < 0.01 and abs(y - 6940000.0) < 0.01


def amostrar(geoms, passo):
    xs, ys, ws = [], [], []
    for g in geoms:
        partes = g.geoms if g.geom_type == "MultiLineString" else [g]
        for p in partes:
            n = max(1, int(round(p.length / passo)))
            d = (np.arange(n) + 0.5) * p.length / n
            pts = shapely.line_interpolate_point(p, d)
            xs.append(shapely.get_x(pts))
            ys.append(shapely.get_y(pts))
            ws.append(np.full(n, p.length / n))
    return np.concatenate(xs), np.concatenate(ys), np.concatenate(ws)


def distancia_ate(x, y, geoms_outra):
    arvore = STRtree(geoms_outra)
    _, dist = arvore.query_nearest(shapely.points(x, y), return_distance=True, all_matches=False)
    return dist


def poligono_municipio(crs_destino):
    with shapefile.Reader(str(MUNICIPIOS), encoding="utf-8") as sf:
        campos = [f[0] for f in sf.fields[1:]]
        i = campos.index("NM_MUN")
        for sr in sf.shapeRecords():
            if sr.record[i].upper() == NOME_MUNICIPIO.upper():
                geom = shape(sr.shape.__geo_interface__)
                t = Transformer.from_crs("EPSG:4674", crs_destino, always_xy=True)
                return shp_transform(t.transform, geom)
    raise ValueError("Município não encontrado.")


def elevacao(x, y, crs_pontos):
    with rasterio.open(DEM) as src:
        if not mesmo_sistema(crs_pontos, CRS.from_user_input(src.crs)):
            x, y = Transformer.from_crs(crs_pontos, src.crs, always_xy=True).transform(x, y)
        banda = src.read(1).astype("float64")
        nodata = src.nodata
        linhas, colunas = rowcol(src.transform, x, y)
        linhas, colunas = np.asarray(linhas), np.asarray(colunas)
    valido = (linhas >= 0) & (linhas < banda.shape[0]) & (colunas >= 0) & (colunas < banda.shape[1])
    z = np.full(len(x), np.nan)
    z[valido] = banda[linhas[valido], colunas[valido]]
    if nodata is not None:
        z[z == nodata] = np.nan
    return z


def completude_correcao(d_a, w_a, m_a, d_p, w_p, m_p, t):
    comp = w_a[m_a & (d_a <= t)].sum() / w_a[m_a].sum()
    corr = w_p[m_p & (d_p <= t)].sum() / w_p[m_p].sum()
    qual = 1 / (1 / comp + 1 / corr - 1)
    return comp * 100, corr * 100, qual * 100


def main(shp_arcpy=SHP_ARCPY, sufixo=""):
    geoms_a, geoms_p = ler_linhas(shp_arcpy), ler_linhas(SHP_PYSHEDS)
    crs_a, crs_p = ler_crs(shp_arcpy), ler_crs(SHP_PYSHEDS)
    print("Rede do ArcPy:", shp_arcpy)
    print("Mesmo sistema de coordenadas nas duas redes:", mesmo_sistema(crs_a, crs_p))
    poligono = poligono_municipio(crs_p)
    area_km2 = poligono.area / 1e6
    print(f"Polígono de {NOME_MUNICIPIO}: {area_km2:.1f} km²")

    xa, ya, wa = amostrar(geoms_a, PASSO_M)
    xp, yp, wp = amostrar(geoms_p, PASSO_M)
    d_a = distancia_ate(xa, ya, geoms_p)  # ArcPy -> PySheds
    d_p = distancia_ate(xp, yp, geoms_a)  # PySheds -> ArcPy

    dentro_a = shapely.contains_xy(poligono, xa, ya)
    dentro_p = shapely.contains_xy(poligono, xp, yp)
    terra_a = dentro_a & (elevacao(xa, ya, crs_p) > 0)
    terra_p = dentro_p & (elevacao(xp, yp, crs_p) > 0)
    todos_a, todos_p = np.ones(len(xa), bool), np.ones(len(xp), bool)

    print(f"\nComprimento ArcPy:   {wa.sum() / 1000:8.1f} km | em terra firme do município: {wa[terra_a].sum() / 1000:8.1f} km")
    print(f"Comprimento PySheds: {wp.sum() / 1000:8.1f} km | em terra firme do município: {wp[terra_p].sum() / 1000:8.1f} km")

    linhas = []
    dominios = [
        ("rede completa (arquivos do repositório)", todos_a, todos_p),
        ("somente terra firme do município", terra_a, terra_p),
    ]
    print("\nCompletude / correção / qualidade (%)")
    for nome, ma, mp in dominios:
        for t in TOLERANCIAS:
            c, r, q = completude_correcao(d_a, wa, ma, d_p, wp, mp, t)
            print(f"  {nome:42s} t={t:3d} m  completude={c:5.1f}  correção={r:5.1f}  qualidade={q:5.1f}")
            linhas.append([nome, t, round(c, 1), round(r, 1), round(q, 1)])
    with open(PASTA / f"resultado_comparacao{sufixo}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["dominio", "tolerancia_m", "completude_pct", "correcao_pct", "qualidade_pct"])
        w.writerows(linhas)

    print("\nDistância entre as redes em terra firme do município (m)")
    for nome, d, m in [("ArcPy -> PySheds", d_a, terra_a), ("PySheds -> ArcPy", d_p, terra_p)]:
        v = d[m]
        print(f"  {nome}: média={v.mean():.1f}  mediana={np.median(v):.1f}  p90={np.percentile(v, 90):.1f}  "
              f"p99={np.percentile(v, 99):.1f}  máx={v.max():.0f}")

    print(f"\nDensidade de drenagem em terra firme (km de canal por km² do município):")
    print(f"  ArcPy   {wa[terra_a].sum() / 1000 / area_km2:.2f}")
    print(f"  PySheds {wp[terra_p].sum() / 1000 / area_km2:.2f}")

    t = 60
    print(f"\nOnde está o que só existe em uma das redes (> {t} m da outra), em km")
    for nome, d, w, dentro, terra in [("só no ArcPy", d_a, wa, dentro_a, terra_a),
                                      ("só no PySheds", d_p, wp, dentro_p, terra_p)]:
        so = d > t
        print(f"  {nome:14s} total={w[so].sum() / 1000:7.1f} | fora do município={w[so & ~dentro].sum() / 1000:7.1f} | "
              f"dentro, mas sem terra (oceano/elev.<=0)={w[so & dentro & ~terra].sum() / 1000:7.1f} | "
              f"em terra firme={w[so & terra].sum() / 1000:7.1f}")

    with open(PASTA / "saidas" / f"pontos{sufixo}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rede", "x", "y", "peso_m", "dist_outra_m", "terra_firme"])
        for nome, x, y, ww, d, tf in [("arcpy", xa, ya, wa, d_a, terra_a), ("pysheds", xp, yp, wp, d_p, terra_p)]:
            for i in range(len(x)):
                w.writerow([nome, round(x[i], 1), round(y[i], 1), round(ww[i], 2), round(d[i], 1), int(tf[i])])
    print(f"\nGravados: resultado_comparacao{sufixo}.csv e saidas/pontos{sufixo}.csv")


if __name__ == "__main__":
    import sys
    # Sem argumentos: compara o shapefile do repositório. Com argumentos:
    #   comparar_redes.py <shapefile do ArcPy> <sufixo dos arquivos de saída>
    if len(sys.argv) >= 3:
        main(Path(sys.argv[1]), sys.argv[2])
    else:
        main()
