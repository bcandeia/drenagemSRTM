# -*- coding: utf-8 -*-
"""
Figura da comparação ArcPy x PySheds (usa saidas/pontos.csv e resultado_comparacao.csv,
gerados por comparar_redes.py).

Rodar com um ambiente que tenha geopandas e matplotlib (ex.: o do tutorial02):
  ..\\..\\tutorial02\\3-open-source\\venv-rotas\\Scripts\\python.exe figura_comparacao.py
"""
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager
from matplotlib.lines import Line2D

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent
TOL = 60  # metros: tolerância usada no mapa

SUPERFICIE, TEXTO, TEXTO2, GRADE, EIXO = "#ffffff", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
AZUL, LARANJA = "#257de0", "#f47230"  # ArcPy, PySheds
CINZA = "#b5b5b5"
MARINHO = "#0e3d7e"  # passo escuro do azul: ArcPy fora de terra firme

_fontes = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams.update({
    "font.family": "Segoe UI" if "Segoe UI" in _fontes else "DejaVu Sans",
    "font.size": 12, "text.color": TEXTO, "axes.labelcolor": TEXTO2,
    "xtick.color": TEXTO2, "ytick.color": TEXTO2,
    "figure.facecolor": SUPERFICIE, "axes.facecolor": SUPERFICIE, "savefig.facecolor": SUPERFICIE,
})


def br(v, casas=1):
    return f"{v:.{casas}f}".replace(".", ",")


def main(sufixo=""):
    pts = pd.read_csv(PASTA / "saidas" / f"pontos{sufixo}.csv")
    met = pd.read_csv(PASTA / f"resultado_comparacao{sufixo}.csv")
    mesmo_mde = sufixo == "_mesmo_mde"
    terra = met[met["dominio"] == "somente terra firme do município"].set_index("tolerancia_m")

    mun = gpd.read_file(RAIZ / "dados" / "entrada" / "SC_Municipios_2023" / "SC_Municipios_2023.shp")
    mun = mun[mun["NM_MUN"].str.upper() == "FLORIANÓPOLIS"].to_crs("EPSG:31982")

    a = pts[pts["rede"] == "arcpy"]
    p = pts[pts["rede"] == "pysheds"]
    ok_a, so_a = a[a["dist_outra_m"] <= TOL], a[a["dist_outra_m"] > TOL]
    so_a_terra, so_a_sem = so_a[so_a["terra_firme"] == 1], so_a[so_a["terra_firme"] == 0]
    so_p = p[p["dist_outra_m"] > TOL]
    km = lambda d: d["peso_m"].sum() / 1000

    fig = plt.figure(figsize=(14, 8.6), dpi=150)
    fig.text(0.035, 0.955, "Sobreposição das redes de drenagem: ArcPy × PySheds",
             fontsize=20, fontweight="bold", va="top")
    entrada = ("mesmo MDE preparado (recortado ao município, sem mar e lagoas)" if mesmo_mde
               else "mesmo SRTM de origem")
    fig.text(0.035, 0.905, f"Florianópolis (SC), {entrada} e limiar de 150 células. Cada ponto é um trecho de cerca de 10 m de canal.",
             fontsize=13, color=TEXTO2, va="top")

    ax = fig.add_axes([0.03, 0.17, 0.33, 0.68])
    mun.boundary.plot(ax=ax, color=EIXO, linewidth=1)
    ax.scatter(ok_a["x"], ok_a["y"], s=0.7, color=CINZA, linewidths=0, zorder=2, rasterized=True)
    ax.scatter(so_p["x"], so_p["y"], s=1.1, color=LARANJA, linewidths=0, zorder=3, rasterized=True)
    ax.scatter(so_a_terra["x"], so_a_terra["y"], s=1.1, color=AZUL, linewidths=0, zorder=4, rasterized=True)
    ax.scatter(so_a_sem["x"], so_a_sem["y"], s=1.1, color=MARINHO, linewidths=0, zorder=5, rasterized=True)
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(""); ax.set_ylabel("")
    for lado in ax.spines.values():
        lado.set_visible(False)
    chave = [
        Line2D([0], [0], color=CINZA, lw=3, label=f"As duas redes concordam (até {TOL} m): {br(km(ok_a), 0)} km"),
        Line2D([0], [0], color=AZUL, lw=3, label=f"Só no ArcPy, em terra firme: {br(km(so_a_terra), 0)} km"),
        Line2D([0], [0], color=MARINHO, lw=3, label=f"Só no ArcPy, sem terra firme: {br(km(so_a_sem), 0)} km"),
        Line2D([0], [0], color=LARANJA, lw=3, label=f"Só no PySheds: {br(km(so_p), 0)} km"),
    ]
    if km(so_a_sem) < 1:  # nada fora de terra firme: a classe some da legenda
        chave.pop(2)
    fig.legend(handles=chave, loc="lower left", bbox_to_anchor=(0.03, 0.055), frameon=False, fontsize=11.5)

    ax2 = fig.add_axes([0.50, 0.30, 0.46, 0.45])
    grupos = [30, 60, 90]
    rotulos = ["30 m\n(1 pixel)", "60 m\n(2 pixels)", "90 m\n(3 pixels)"]
    espes = 0.30
    for i, t in enumerate(grupos):
        y = len(grupos) - 1 - i
        for dy, col, valor in [(+0.19, AZUL, terra.loc[t, "completude_pct"]), (-0.19, LARANJA, terra.loc[t, "correcao_pct"])]:
            ax2.barh(y + dy, valor, height=espes, color=col, zorder=3)
            ax2.text(valor + 1.2, y + dy, f"{br(valor)}%", va="center", fontsize=12.5, fontweight="bold")
    ax2.set_xlim(0, 100)
    ax2.set_ylim(-0.6, 2.6)
    ax2.set_yticks([2, 1, 0])
    ax2.set_yticklabels(rotulos, fontsize=12, color=TEXTO)
    ax2.set_xticks([0, 25, 50, 75, 100])
    ax2.set_xticklabels([f"{v}%" for v in [0, 25, 50, 75, 100]])
    ax2.grid(axis="x", color=GRADE, linewidth=1, zorder=0)
    ax2.tick_params(length=0)
    for lado in ["top", "right", "bottom"]:
        ax2.spines[lado].set_visible(False)
    ax2.spines["left"].set_color(EIXO)
    ax2.set_title("Quanto de uma rede a outra também encontra (só em terra firme)",
                  loc="left", fontsize=13.5, fontweight="bold", pad=34)
    ax2.text(0, 1.065, "Tolerância: distância máxima entre as duas linhas para contar como a mesma.",
             transform=ax2.transAxes, fontsize=11.5, color=TEXTO2)
    chave2 = [
        Line2D([0], [0], color=AZUL, lw=6, label="Parte do ArcPy que o PySheds também encontra"),
        Line2D([0], [0], color=LARANJA, lw=6, label="Parte do PySheds que o ArcPy também encontra"),
    ]
    ax2.legend(handles=chave2, loc="upper left", bbox_to_anchor=(0, -0.08), frameon=False, fontsize=11.5)

    fig.text(0.50, 0.095, "Fora de terra firme: "
             f"{br(km(a) - km(a[a['terra_firme'] == 1]), 0)} km do ArcPy (de {br(km(a), 0)} km) e "
             f"{br(km(p) - km(p[p['terra_firme'] == 1]), 0)} km do PySheds (de {br(km(p), 0)} km).",
             fontsize=12.5, color=TEXTO, fontweight="bold", va="top")
    fig.text(0.035, 0.02, "Terra firme: dentro do polígono do município (IBGE 2023) e com elevação SRTM maior que zero. "
             "Fora dela entram o oceano e o terreno ao nível do mar.\n"
             "Método do buffer: completude e correção entre redes de linhas (Heipke et al., 1997). Fonte: repositório drenagemSRTM.",
             fontsize=10, color=TEXTO2, va="bottom", linespacing=1.4)
    destino = PASTA / f"figura_sobreposicao{sufixo}.png"
    fig.savefig(destino, dpi=150)
    print("gerada:", destino)


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else "")
