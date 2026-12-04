"""Rede neural para o Flappy, treinada por neuroevolução (ver ../comum/neuro.py).

Entradas: altura relativa ao vão, velocidade vertical, distância ao cano, tamanho do vão,
diferença de altura entre o próximo vão e o seguinte. Saída > 0 -> bate a asa.

    python ml.py   -> treina e salva rede_flappy.json + treino_flappy.csv
"""
import os
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PASTA, "..", "comum"))
from neuro import MLP, evoluir, salvar_hist  # noqa: E402

from flappy import Flappy  # noqa: E402

ARQ = os.path.join(PASTA, "rede_flappy.json")
TAM = [5, 6, 1]
CANOS_TREINO = 300


def entradas(o):
    return [(o["y"] - o["centro"]) / 100, o["vy"] / 10, o["dx"] / 200, (o["centro2"] - o["centro"]) / 100, o["vao"] / 100]


def bot_de(rede):
    def bot(o):
        return float(rede(entradas(o))[0]) > 0
    bot.nome = "rede neural (neuroevolução)"
    return bot


def aptidao(rede, g):
    b = bot_de(rede)
    total = 0
    for s in (2 * g, 2 * g + 1):
        j = Flappy(5000 + s)
        while j.vivo and j.pontos < CANOS_TREINO:
            j.passo(b(j.observar()))
        total += j.frame
    return total / 2


def carregar():
    return bot_de(MLP.carregar(ARQ))


if __name__ == "__main__":
    rede, hist = evoluir(TAM, aptidao, pop=50, elite=8, geracoes=40)
    rede.salvar(ARQ)
    salvar_hist(os.path.join(PASTA, "treino_flappy.csv"), hist)
    print("rede salva em", ARQ)
