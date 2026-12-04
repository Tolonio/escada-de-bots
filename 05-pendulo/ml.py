"""Rede neural para o pêndulo, treinada por neuroevolução (ver ../comum/neuro.py).

Recebe o estado (x, dx, theta, dtheta) e devolve a força. Não conhece a física.

    python ml.py   -> treina e salva rede_pendulo.json + treino_pendulo.csv
"""
import os
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PASTA, "..", "comum"))
from neuro import MLP, evoluir, salvar_hist  # noqa: E402

import pendulo  # noqa: E402
from pendulo import Pendulo, FMAX, PASSOS, DT  # noqa: E402

ARQ = os.path.join(PASTA, "rede_pendulo.json")
TAM = [4, 6, 1]


def entradas(o):
    return [o["x"] / 2.4, o["dx"] / 2, o["teta"] / 0.21, o["dteta"] / 2]


def bot_de(rede):
    def bot(o):
        return FMAX * float(rede(entradas(o))[0])
    bot.nome = "rede neural (neuroevolução)"
    return bot


def aptidao(rede, g):
    b = bot_de(rede)
    total = 0.0
    for s in (3 * g, 3 * g + 1, 3 * g + 2):
        p = Pendulo(3000 + s)
        while p.vivo and p.passos < PASSOS:
            p.passo(b(p.observar()))
        # sobreviver é o principal; ficar perto do centro desempata
        total += p.passos * DT - 0.5 * abs(p.s[0])
    return total / 3


def carregar():
    return bot_de(MLP.carregar(ARQ))


if __name__ == "__main__":
    pendulo.PETELECO = 1.2          # treina com petelecos mais fortes (mais robusta)
    rede, hist = evoluir(TAM, aptidao, pop=50, elite=8, geracoes=60, alvo=59.0)
    rede.salvar(ARQ)
    salvar_hist(os.path.join(PASTA, "treino_pendulo.csv"), hist)
    print("rede salva em", ARQ)
