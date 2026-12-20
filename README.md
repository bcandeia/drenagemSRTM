# Extração de rede de drenagem a partir de SRTM — duas abordagens

Este projeto resolve o mesmo problema — extrair a rede de drenagem de uma bacia
hidrográfica a partir de um Modelo Digital de Elevação (DEM/SRTM) — de duas
formas diferentes, para comparar abordagens.

**Objetivo:** a partir de um raster de elevação, gerar a rede de canais de
drenagem de uma área de estudo, através da sequência clássica de análise
hidrológica: preenchimento de depressões, direção de fluxo, fluxo acumulado,
limiar condicional e conversão para vetor.

Este projeto acompanha a publicação no LinkedIn:
📝 [Se quisermos agir antes que a água suba, precisamos saber por onde ela corre](https://www.linkedin.com/pulse/se-quisermos-agir-antes-que-%C3%A1gua-suba-precisamos-saber-bruna-candeia-ykaff/)

E também a publicação acadêmica:
> CANDEIA, Bruna Araujo; SILVA, Nathália de Oliveira; VALDEVINO, Diego da Silva.
> Extração de redes de drenagem a partir de imagens SRTM com código stand-alone
> através do ArcPy Package. In: SIMPÓSIO BRASILEIRO DE SENSORIAMENTO REMOTO, 20.,
> 2023, Florianópolis. Anais [...]. São José dos Campos: INPE, 2023.

## Estrutura do projeto

```
drenagemSRTM/
├── dados/
│   ├── entrada/               # DEM e shapefile de município (ver instruções abaixo)
│   └── resultados/
│       ├── arcpy/             # stream_final.shp — saída do script ArcPy
│       └── pysheds/           # rede_drenagem_pysheds.shp — saída do script PySheds
├── 1-arcgis-arcpy/
│   ├── README.md
│   └── drenagem_arcpy.py      # versão com ArcPy (Esri) — requer licença
├── 2-open-source/
│   ├── README.md
│   └── drenagem_pysheds.py    # versão com PySheds (open-source) — sem licença
└── comparacao/                # sobreposição e métricas das duas redes
    ├── comparar_redes.py
    ├── figura_comparacao.py
    ├── drenagem_arcpy_dem_preparado.py
    ├── resultado_comparacao_mesmo_mde.csv
    └── figura_sobreposicao_mesmo_mde.png
```

## As duas abordagens

### 1. ArcPy (Esri)
Script stand-alone em Python usando o ArcPy Package e a extensão Spatial
Analyst do ArcGIS Pro. Requer licença ArcGIS ativa. O script lê o SRTM
original diretamente, sem recorte nem máscara do mar.

### 2. Open-source (PySheds)
Mesma sequência de análise hidrológica (fill → flow direction → flow
accumulation → limiar → stream extraction), usando a biblioteca gratuita
e multiplataforma PySheds. Não depende de licença — qualquer pessoa pode
clonar este repositório, baixar um DEM público e rodar a análise localmente.
O script prepara o DEM antes da análise: recorta ao município e marca como
NoData o que está no nível do mar (no SRTM, o oceano tem elevação 0, e não
NoData). Sem essa etapa, o fluxo vai para o mar e a rede sai com listras
paralelas.

## Resultados

A pasta `dados/resultados/` contém os shapefiles da última versão validada de
cada abordagem — prontos para abrir no ArcGIS, QGIS ou qualquer SIG, sem
precisar rodar nada. Ao executar os scripts, a saída vai para `saida/` (dentro
de cada pasta de metodologia); copiar para `dados/resultados/` é uma decisão
consciente de "esse resultado estou endossando."

> O shapefile de `arcpy/` foi gerado a partir do SRTM original, sem recorte nem
> máscara do mar; o de `pysheds/`, a partir do DEM preparado. O de
> `arcpy_dem_preparado/` é o resultado do ArcPy sobre o **mesmo DEM preparado**
> do PySheds: é ele que deve ser aberto ao lado do `pysheds/` para comparar as
> duas ferramentas com a mesma entrada. A comparação feita com esses dois está
> abaixo e em `comparacao/`.

## Comparação das duas redes

Para comparar as ferramentas e não o preparo do dado, o fluxo do ArcPy foi
rodado também sobre o **mesmo DEM preparado** usado pelo PySheds
(`comparacao/drenagem_arcpy_dem_preparado.py`), com o mesmo limiar de 150
células. As duas redes foram então sobrepostas, apenas em terra firme
(dentro do município e com elevação SRTM maior que zero).

![Sobreposição das redes de drenagem do ArcPy e do PySheds sobre o mesmo DEM preparado, em Florianópolis. À esquerda, o mapa com os trechos em que as redes concordam, os só do ArcPy e os só do PySheds. À direita, a parte de cada rede que a outra também encontra: 76% a 81% com tolerância de 60 m.](comparacao/figura_sobreposicao_mesmo_mde.png)

**Método.** Cada rede é amostrada em pontos a cada ~10 m. Para cada ponto mede-se
a distância até a linha mais próxima da outra rede. Com uma tolerância *t*
(30, 60 e 90 m, ou 1, 2 e 3 pixels do SRTM):

- **completude:** parte do comprimento do ArcPy que está a até *t* do PySheds;
- **correção:** parte do comprimento do PySheds que está a até *t* do ArcPy;
- **qualidade:** 1 / (1/completude + 1/correção − 1).

Completude, correção e qualidade, calculadas com buffer em torno da rede de
comparação, são as medidas de avaliação propostas por Heipke, Mayer e
Wiedemann (1997), *Evaluation of automatic road extraction*, originalmente
para avaliar a extração automática de eixos de estradas. A fórmula da
qualidade acima é a desse trabalho; aqui, as três medidas foram aplicadas à
comparação entre duas redes de drenagem.

**Resultado, em terra firme, com a mesma entrada:**

| Tolerância | Completude (ArcPy encontrado no PySheds) | Correção (PySheds encontrado no ArcPy) | Qualidade |
|---|---|---|---|
| 30 m (1 pixel) | 63,3% | 68,6% | 49,1% |
| 60 m (2 pixels) | 76,1% | 81,0% | 64,5% |
| 90 m (3 pixels) | 84,1% | 88,0% | 75,5% |

- Distância mediana entre as redes: cerca de 20 m (menos de um pixel).
- Comprimento da rede em terra firme: 603 km no ArcPy e 541 km no PySheds
  (densidade de drenagem de 0,89 e 0,80 km/km²).
- Com o SRTM original, sem máscara, 182 km (24%) da rede do ArcPy ficaram sobre
  células de elevação menor ou igual a zero ou fora do município (mar e
  superfícies planas ao nível do mar). Com o DEM preparado esse trecho
  desaparece, e a concordância em terra firme praticamente não muda
  (76,7% e 80,0% a 60 m, em `resultado_comparacao.csv`).

**Limites desta comparação**

- Mede **concordância entre as duas redes**, não acurácia. Nenhuma delas foi
  comparada com hidrografia de referência.
- Cerca de 20% de cada rede não tem par na outra, mesmo com a mesma entrada. A
  causa não foi investigada.
- "Terra firme" usa a regra elevação > 0, que é uma aproximação. O mais
  adequado é uma máscara de água, como a do SRTM Water Body Data.

**Como reproduzir** (a partir de `comparacao/`; o primeiro comando usa o Python
do ArcGIS Pro, os demais o ambiente do PySheds e um com matplotlib e geopandas):

```bash
propy.bat drenagem_arcpy_dem_preparado.py
python comparar_redes.py saidas/arcpy_dem_preparado/stream_final.shp _mesmo_mde
python figura_comparacao.py _mesmo_mde
```

Sem argumentos, `comparar_redes.py` compara os shapefiles de `dados/resultados/`.
As saídas intermediárias ficam em `comparacao/saidas/`, que não é versionada.

## Dados de entrada

Os arquivos de entrada **não estão no repositório** por serem muito grandes.
Baixe-os e coloque em `dados/entrada/` antes de rodar qualquer script:

| Arquivo | Fonte | Como obter |
|---|---|---|
| `srtm.tif` | USGS / INPE | Baixe o tile SRTM 30m que cobre sua área de estudo em [EarthExplorer](https://earthexplorer.usgs.gov/), [Alaska SAR Facility](https://search.asf.alaska.edu/) ou [OpenTopography](https://opentopography.org/). No projeto original, foi usado o tile que cobre **Florianópolis/SC**. |
| `SC_Municipios_2023/` (shapefile) | IBGE | [IBGE Geociências](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais.html) → Malhas territoriais → Municípios → selecione o **estado da sua área de estudo** → 2023. No projeto original: **Santa Catarina (SC)**. Extraia o `.zip` dentro de `dados/entrada/`. |

## Por que duas versões?

O ArcPy é o padrão em muitas prefeituras e órgãos públicos que já operam com
licenciamento Esri. O PySheds permite replicar a mesma metodologia sem custo
de licença, em qualquer sistema operacional — útil para portfólio, ensino, ou
times sem acesso a ferramentas proprietárias. Este projeto documenta as duas,
mantendo a mesma lógica metodológica publicada no SBSR 2023.
