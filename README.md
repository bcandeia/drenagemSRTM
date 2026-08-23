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
├── 1-arcgis-arcpy/
│   ├── README.md            # contexto + link da publicação
│   └── drenagem_arcpy.py    # versão original, via ArcPy (Esri)
└── 2-open-source/
    ├── README.md            # instruções + onde baixar um SRTM gratuito
    └── drenagem_whitebox.py # mesma análise, via WhiteboxTools (open-source)
```

## As duas abordagens

### 1. ArcPy (Esri)
Script stand-alone em Python usando o ArcPy Package e a extensão Spatial
Analyst do ArcGIS. Requer licença ArcGIS Desktop/Pro ativa.

### 2. Open-source (WhiteboxTools)
Mesma sequência de análise hidrológica (fill → flow direction → flow
accumulation → limiar → stream extraction), usando a biblioteca gratuita e
multiplataforma WhiteboxTools. Não depende de licença — qualquer pessoa pode
clonar este repositório, baixar um DEM público e rodar a análise localmente.

## Por que duas versões?

O ArcPy é o padrão em muitas prefeituras e órgãos públicos que já operam com
licenciamento Esri. Já o WhiteboxTools permite replicar a mesma metodologia
sem custo de licença, em qualquer sistema operacional — útil para portfólio,
ensino, ou times sem acesso a ferramentas proprietárias. Este projeto documenta
as duas, mantendo a mesma lógica metodológica publicada no SBSR 2023.
