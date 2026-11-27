"""
Mapa geografico do alimentador: le as coordenadas (buscoords.csv) e desenha
o circuito (linhas + barras) sobre o plano longitude/latitude, com opcao de
destacar um subconjunto de barras (ex.: um trecho extraido).
"""
import csv
from collections import deque
from pathlib import Path

import matplotlib.pyplot as plt

from tcc2026.configuracao import PASTA_ALIMENTADOR_REDUZIDO
from tcc2026.nucleo import graficos


def _coordenada_com_fallback(barra: str | None, coordenadas: dict, grafo) -> tuple[float, float] | None:
    """
    Devolve a coordenada de uma barra, com busca em largura (BFS) pelo grafo
    ate a barra conectada mais proxima que tenha coordenada, caso a propria
    barra nao tenha uma.

    Motivo: algumas barras (ex.: a barra de origem, cujo nome vem de um
    identificador de segmento "SEGM#..." da BDGD, nao de um ponto "NODE#...")
    nao tem coordenada propria em buscoords.csv, que so atribui coordenadas a
    pontos (postes/nos), nao a segmentos (trechos de linha). Sem esse
    fallback, o marcador correspondente simplesmente nao e desenhado, sem
    aviso.

    Entradas:
        barra: nome da barra (ja em maiusculas, sem sufixo de fase), ou None.
        coordenadas: dicionario {barra: (longitude, latitude)}.
        grafo: grafo eletrico do alimentador, para a busca por vizinhanca.
    Saida:
        tupla (longitude, latitude) da barra ou da mais proxima conectada
        com coordenada conhecida; None se nenhuma for encontrada.
    """
    if not barra:
        return None
    if barra in coordenadas:
        return coordenadas[barra]
    if barra not in grafo:
        return None
    visitados = {barra}
    fila = deque([barra])
    while fila:
        atual = fila.popleft()
        for vizinho in grafo.neighbors(atual):
            if vizinho in coordenadas:
                return coordenadas[vizinho]
            if vizinho not in visitados:
                visitados.add(vizinho)
                fila.append(vizinho)
    return None


def carregar_coordenadas(pasta_alimentador: Path = PASTA_ALIMENTADOR_REDUZIDO) -> dict:
    """
    Le o arquivo buscoords.csv do alimentador (colunas PAC, long, lat) e
    devolve as coordenadas por barra.

    Entradas:
        pasta_alimentador: pasta com o arquivo buscoords.csv.
    Saida:
        dicionario {barra: (longitude, latitude)}, barra em maiusculas, sem
        sufixo de fase.
    """
    caminho = pasta_alimentador / "buscoords.csv"
    coordenadas = {}
    with open(caminho, encoding="utf-8", errors="replace") as arquivo:
        leitor = csv.reader(arquivo)
        next(leitor, None)
        for linha in leitor:
            if len(linha) >= 3:
                try:
                    coordenadas[linha[0].strip().upper()] = (float(linha[1]), float(linha[2]))
                except ValueError:
                    continue
    return coordenadas


def plotar_mapa_geografico(grafo, coordenadas: dict, caminho_arquivo: Path, descricao: str,
                            barras_destaque: set | None = None,
                            barra_origem: str | None = None,
                            cor_destaque: str = "#c53030",
                            rotulo_destaque: str = "Trecho em destaque") -> Path:
    """
    Desenha o circuito (linhas MT + ligacoes de transformador) sobre o
    plano longitude/latitude, com as barras de um subconjunto opcional
    destacadas em outra cor.

    Entradas:
        grafo: grafo eletrico do alimentador (ver grafo_alimentador.construir_grafo_eletrico).
        coordenadas: dicionario {barra: (longitude, latitude)} (ver carregar_coordenadas).
        caminho_arquivo: caminho do arquivo .png de saida.
        descricao: descricao curta da figura, registrada em descricoes.json.
        barras_destaque: conjunto opcional de barras a destacar (ex.: um
            trecho extraido); barras sem coordenada disponivel sao ignoradas.
        barra_origem: barra de origem do alimentador, desenhada com marcador
            proprio, se informada e tiver coordenada disponivel.
        cor_destaque: cor (hex) das barras/linhas do subconjunto destacado.
        rotulo_destaque: rotulo da legenda do subconjunto destacado.
    Saida:
        o proprio caminho_arquivo, apos salvar.
    """
    barras_destaque = barras_destaque or set()
    graficos.aplicar_estilo_padrao()
    fig, eixo = plt.subplots(figsize=(8, 8))

    for b1, b2 in grafo.edges():
        if b1 in coordenadas and b2 in coordenadas:
            (x1, y1), (x2, y2) = coordenadas[b1], coordenadas[b2]
            cor = cor_destaque if (b1 in barras_destaque and b2 in barras_destaque) else "#cbd5e0"
            zorder = 3 if cor == cor_destaque else 1
            eixo.plot([x1, x2], [y1, y2], color=cor, linewidth=1.0, zorder=zorder)

    xs_fundo = [coordenadas[b][0] for b in grafo.nodes() if b in coordenadas and b not in barras_destaque]
    ys_fundo = [coordenadas[b][1] for b in grafo.nodes() if b in coordenadas and b not in barras_destaque]
    eixo.scatter(xs_fundo, ys_fundo, s=6, color="#a0aec0", zorder=2, label="Demais barras")

    if barras_destaque:
        xs_dest = [coordenadas[b][0] for b in barras_destaque if b in coordenadas]
        ys_dest = [coordenadas[b][1] for b in barras_destaque if b in coordenadas]
        eixo.scatter(xs_dest, ys_dest, s=22, color=cor_destaque, zorder=4, label=rotulo_destaque)

    coordenada_origem = _coordenada_com_fallback(barra_origem, coordenadas, grafo)
    if coordenada_origem is not None:
        x0, y0 = coordenada_origem
        eixo.scatter([x0], [y0], s=160, color="#2b6cb0", marker="s",
                     zorder=5, edgecolors="white", linewidths=1.2,
                     label="Barra de origem")

    eixo.legend(loc="best", fontsize=8, framealpha=0.9)
    eixo.set_xlabel("Longitude")
    eixo.set_ylabel("Latitude")
    eixo.set_aspect("equal", adjustable="datalim")
    fig.tight_layout()
    return graficos.salvar_figura(fig, caminho_arquivo, descricao)


def plotar_mapa_geografico_multi(grafo, coordenadas: dict, caminho_arquivo: Path, descricao: str,
                                  destaques: list[tuple] | None = None,
                                  barra_origem: str | None = None) -> Path:
    """
    Variante de plotar_mapa_geografico que aceita varios subconjuntos de
    destaque simultaneos (ex.: varios trechos extraidos), cada um com sua
    propria cor e rotulo de legenda, numa unica figura.

    Entradas:
        grafo, coordenadas, caminho_arquivo, descricao: ver plotar_mapa_geografico.
        destaques: lista de tuplas (barras, cor, rotulo), desenhadas na
            ordem dada; barras sem coordenada disponivel sao ignoradas.
        barra_origem: barra de origem do alimentador, desenhada com marcador
            proprio, se informada e tiver coordenada disponivel.
    Saida:
        o proprio caminho_arquivo, apos salvar.
    """
    destaques = destaques or []
    graficos.aplicar_estilo_padrao()
    fig, eixo = plt.subplots(figsize=(8, 8))

    todas_destaque = set()
    for barras, _cor, _rotulo in destaques:
        todas_destaque |= barras

    for b1, b2 in grafo.edges():
        if b1 in coordenadas and b2 in coordenadas:
            cor_aresta, zorder = "#cbd5e0", 1
            for barras, cor, _rotulo in destaques:
                if b1 in barras and b2 in barras:
                    cor_aresta, zorder = cor, 3
                    break
            (x1, y1), (x2, y2) = coordenadas[b1], coordenadas[b2]
            eixo.plot([x1, x2], [y1, y2], color=cor_aresta, linewidth=1.0, zorder=zorder)

    xs_fundo = [coordenadas[b][0] for b in grafo.nodes() if b in coordenadas and b not in todas_destaque]
    ys_fundo = [coordenadas[b][1] for b in grafo.nodes() if b in coordenadas and b not in todas_destaque]
    eixo.scatter(xs_fundo, ys_fundo, s=6, color="#a0aec0", zorder=2, label="Demais barras")

    for indice, (barras, cor, rotulo) in enumerate(destaques):
        xs_dest = [coordenadas[b][0] for b in barras if b in coordenadas]
        ys_dest = [coordenadas[b][1] for b in barras if b in coordenadas]
        eixo.scatter(xs_dest, ys_dest, s=22, color=cor, zorder=4 + indice, label=rotulo)

    coordenada_origem = _coordenada_com_fallback(barra_origem, coordenadas, grafo)
    if coordenada_origem is not None:
        x0, y0 = coordenada_origem
        eixo.scatter([x0], [y0], s=160, color="#2b6cb0", marker="s",
                     zorder=10, edgecolors="white", linewidths=1.2,
                     label="Barra de origem")

    eixo.legend(loc="best", fontsize=8, framealpha=0.9)
    eixo.set_xlabel("Longitude")
    eixo.set_ylabel("Latitude")
    eixo.set_aspect("equal", adjustable="datalim")
    fig.tight_layout()
    return graficos.salvar_figura(fig, caminho_arquivo, descricao)
