# Abordagem 1: ArcPy (Esri)

O contexto completo desta análise, incluindo a motivação, está publicado no LinkedIn:

📝 [Se quisermos agir antes que a água suba, precisamos saber por onde ela corre](https://www.linkedin.com/pulse/se-quisermos-agir-antes-que-%C3%A1gua-suba-precisamos-saber-bruna-candeia-ykaff/)

**Resumo:** extração de rede de drenagem a partir de um DEM/SRTM, usando o
ArcPy Package e a extensão Spatial Analyst do ArcGIS Pro, através da sequência
clássica de análise hidrológica: Fill, Flow Direction, Flow Accumulation,
Con (limiar condicional) e Stream to Feature.

**Requisitos:** licença ArcGIS Pro ativa, com a extensão Spatial Analyst habilitada.

Referência acadêmica:
> CANDEIA, Bruna Araujo; SILVA, Nathália de Oliveira; VALDEVINO, Diego da Silva.
> Extração de redes de drenagem a partir de imagens SRTM com código stand-alone
> através do ArcPy Package. In: SIMPÓSIO BRASILEIRO DE SENSORIAMENTO REMOTO, 20.,
> 2023, Florianópolis. Anais [...]. São José dos Campos: INPE, 2023.
> Disponível em: <https://proceedings.science/sbsr-2023/papers/extracao-de-redes-de-drenagem-a-partir-de-imagens-srtm-com-codigo-stand-alone-at?lang=en>.

## Como rodar

```bash
python drenagem_arcpy.py
```

O script usa caminhos dinâmicos baseados na localização do arquivo — não é
necessário ajustar nenhum caminho, desde que a pasta `dados/entrada/srtm.tif`
exista na raiz do repositório.

## O que o script faz

| Etapa | Função ArcPy | Descrição |
|---|---|---|
| 1 | `Fill` | Preenche depressões no DEM |
| 2 | `FlowDirection` | Calcula direção de fluxo (D8) |
| 3 | `FlowAccumulation` | Calcula fluxo acumulado |
| 4 | `Con` | Aplica limiar (> 150 células) |
| 5 | `StreamToFeature` | Converte raster de canais em vetor com topologia |

Os arquivos intermediários (fill, fd, fa, con_final) e o resultado final
(`stream_final.shp`) são salvos em `saida/`, criada automaticamente.

> O script lê o SRTM original, sem recorte nem máscara do mar (no SRTM, o
> oceano tem elevação 0). Para comparar com a versão PySheds usando exatamente
> a mesma entrada, veja [`../comparacao`](../comparacao) e a seção "Comparação
> das duas redes" no [README raiz](../README.md).

---

⬅️ [Voltar para a visão geral do projeto](../README.md)
