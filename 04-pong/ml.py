"""Rede neural para a raquete, treinada por neuroevolução (ver ../comum/neuro.py).

Ela recebe a posição e a velocidade da bola e da raquete (NÃO recebe a predição
de onde a bola vai chegar) e devolve a aceleração. Precisa descobrir sozinha
que deve se antecipar.

    python ml.py   -> treina e salva rede_pong.json + treino_pong.csv
"""
import os
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PASTA, "..", "comum"))
from neuro import MLP, evoluir, salvar_hist  # noqa: E402

from pong import Pong, LARG, ALT, AMAX  # noqa: E402

ARQ = os.path.join(PASTA, "rede_pong.json")
TAM = [7, 10, 1]
REB_TREINO = 60


def entradas(o):
    return [(o["y"] - o["p"]) / ALT, o["x"] / LARG, o["vx"] / 16, o["vy"] / 16,
            o["v"] / 12, o["p"] / ALT - 0.5, o["y"] / ALT - 0.5]


def bot_de(rede):
    def bot(o):
        return AMAX * float(rede(entradas(o))[0])
    bot.nome = "rede neural (neuroevolução)"
    return bot


def aptidao(rede, g):
    b = bot_de(rede)
    total = 0.0
    for s in (3 * g, 3 * g + 1, 3 * g + 2):
        j = Pong(7000 + s)
        while j.vivo and j.rebatidas < REB_TREINO:
            j.passo(b(j.observar()))
        total += j.rebatidas
    return total / 3


def carregar():
    return bot_de(MLP.carregar(ARQ))


if __name__ == "__main__":
    rede, hist = evoluir(TAM, aptidao, pop=60, elite=8, geracoes=60, alvo=REB_TREINO)
    rede.salvar(ARQ)
    salvar_hist(os.path.join(PASTA, "treino_pong.csv"), hist)
    print("rede salva em", ARQ)
