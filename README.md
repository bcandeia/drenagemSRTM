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
└── 2-open-source/
    ├── README.md
    └── drenagem_pysheds.py    # versão com PySheds (open-source) — sem licença
```

## As duas abordagens

### 1. ArcPy (Esri)
Script stand-alone em Python usando o ArcPy Package e a extensão Spatial
Analyst do ArcGIS Pro. Requer licença ArcGIS ativa. Processa o SRTM original
diretamente — o ArcPy ignora células NoData nativamente em todos os passos
do pipeline hidrológico.

### 2. Open-source (PySheds)
Mesma sequência de análise hidrológica (fill → flow direction → flow
accumulation → limiar → stream extraction), usando a biblioteca gratuita
e multiplataforma PySheds. Não depende de licença — qualquer pessoa pode
clonar este repositório, baixar um DEM público e rodar a análise localmente.

## Resultados

A pasta `dados/resultados/` contém os shapefiles da última versão validada de
cada abordagem — prontos para abrir no ArcGIS, QGIS ou qualquer SIG, sem
precisar rodar nada. Ao executar os scripts, a saída vai para `saida/` (dentro
de cada pasta de metodologia); copiar para `dados/resultados/` é uma decisão
consciente de "esse resultado estou endossando."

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
