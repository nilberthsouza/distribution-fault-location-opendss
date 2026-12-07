"""
Secao 12: figuras combinadas (Takagi compensado e reatancia compensada e
corrigida juntos) a partir dos resultados ja calculados nas Secoes 6 e 7
(resultados/06_takagi, resultados/07_reatancia_compensada_corrigida), sem
rerodar nenhuma simulacao no OpenDSS. Criada para substituir as figuras
separadas por metodo dessas duas secoes, apos elas serem fundidas em uma
unica secao no texto do TCC.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from tcc2026.nucleo import graficos

NOME_TAKAGI = "Takagi compensado"
NOME_REATANCIA = "Reatância compensada e corrigida"


def gerar_dispersao_combinada(pasta_takagi: Path, pasta_reatancia: Path, pasta_saida: Path) -> None:
    """
    Combina a distancia real x estimada das 300 barras MT do alimentador
    completo, dos dois metodos, em uma unica figura de dispersao.

    Entradas:
        pasta_takagi: pasta de resultados da Secao 6 (contem
            takagi_resultados.csv).
        pasta_reatancia: pasta de resultados da Secao 7 (contem
            reatancia_compensada_resultados.csv).
        pasta_saida: pasta onde salvar a figura combinada.
    Saida:
        nenhuma (salva o .png em pasta_saida).
    """
    takagi = pd.read_csv(pasta_takagi / "takagi_resultados.csv")
    takagi["metodo"] = NOME_TAKAGI
    reatancia = pd.read_csv(pasta_reatancia / "reatancia_compensada_resultados.csv")
    reatancia["metodo"] = NOME_REATANCIA
    tabela = pd.concat([takagi, reatancia], ignore_index=True)

    graficos.aplicar_estilo_padrao()
    fig, eixo = plt.subplots(figsize=(7, 6))
    sns.scatterplot(data=tabela, x="distancia_real_km", y="distancia_estimada_km", hue="metodo",
                     style="metodo", alpha=0.55, s=35, ax=eixo)
    limite = max(tabela["distancia_real_km"].max(), tabela["distancia_estimada_km"].max()) * 1.05
    eixo.plot([0, limite], [0, limite], linestyle="--", color="black", linewidth=1, label="Real (y = x)")
    eixo.set_xlabel("Distância real da falta (km)")
    eixo.set_ylabel("Distância estimada (km)")
    eixo.legend(title="", fontsize=9)
    sns.despine(ax=eixo)
    graficos.salvar_figura(
        fig, pasta_saida / "dispersao_combinada_alimentador_completo.png",
        "Distância real vs. estimada pelos dois métodos, nas 300 barras MT do alimentador completo."
    )


def gerar_carregamento_combinado(pasta_takagi: Path, pasta_reatancia: Path, pasta_saida: Path) -> None:
    """
    Combina o erro (estimado - real) por fator de carregamento das 300
    barras MT do alimentador completo, dos dois metodos, em uma unica
    figura com dois paineis lado a lado.

    Entradas:
        pasta_takagi: pasta de resultados da Secao 6 (contem
            carregamento_global_resultados.csv).
        pasta_reatancia: pasta de resultados da Secao 7 (idem).
        pasta_saida: pasta onde salvar a figura combinada.
    Saida:
        nenhuma (salva o .png em pasta_saida).
    """
    takagi = pd.read_csv(pasta_takagi / "carregamento_global_resultados.csv")
    takagi["metodo"] = NOME_TAKAGI
    reatancia = pd.read_csv(pasta_reatancia / "carregamento_global_resultados.csv")
    reatancia["metodo"] = NOME_REATANCIA
    tabela = pd.concat([takagi, reatancia], ignore_index=True)

    graficos.plotar_erro_combinado_por_carregamento(
        tabela, pasta_saida, "carregamento_erro_combinado_alimentador_completo.png")


def executar_comparacao_alimentador_completo(pasta_saida: Path, pasta_takagi: Path, pasta_reatancia: Path) -> None:
    """
    Gera as duas figuras combinadas (dispersao e carregamento) a partir
    dos resultados ja calculados nas Secoes 6 e 7.

    Entradas:
        pasta_saida: pasta de resultados desta secao (12).
        pasta_takagi: pasta de resultados da Secao 6.
        pasta_reatancia: pasta de resultados da Secao 7.
    Saida:
        nenhuma (efeitos colaterais: arquivos gravados em pasta_saida).
    """
    pasta_saida.mkdir(parents=True, exist_ok=True)
    gerar_dispersao_combinada(pasta_takagi, pasta_reatancia, pasta_saida)
    gerar_carregamento_combinado(pasta_takagi, pasta_reatancia, pasta_saida)
