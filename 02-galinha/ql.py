"""Q-learning tabular para a galinha.

A galinha "enxerga" só a vizinhança (7 bits):
  perigo no próximo tique em: cima, aqui, esquerda, direita, baixo
  perigo daqui a 2 tiques em cima
  se a linha de cima já é a chegada
Isso dá 128 estados x 5 ações. Ela não sabe as regras: aprende por recompensa
(+1 ao subir, +10 ao atravessar, -20 ao ser atropelada, -0,05 por tique parado).

    python ql.py   -> treina e salva q_galinha.json + treino_galinha.csv
"""
import json
import os
import random

from galinha import Rua, LINHAS, COLS, MOVS, TIQUES, jogar_partida

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_Q = os.path.join(PASTA, "q_galinha.json")


def estado(rua):
    r, c, t = rua.r, rua.c, rua.t
    def p(dr, dc, k):
        nr, nc = r + dr, c + dc
        if not (0 <= nc < COLS) or nr < 0:
            return 1
        return int(rua.ocupado(min(nr, LINHAS - 1), nc, t + k))
    bits = [p(1, 0, 1), p(0, 0, 1), p(0, -1, 1), p(0, 1, 1), p(-1, 0, 1), p(1, 0, 2),
            int(r + 1 == LINHAS - 1)]
    return sum(b << i for i, b in enumerate(bits))


def treinar(partidas=400, alfa=0.2, gama=0.9, seed=0, log=print):
    rng = random.Random(seed)
    Q = [[0.0] * 5 for _ in range(128)]
    hist = []
    for ep in range(partidas):
        eps = max(0.02, 1.0 - ep / (partidas * 0.6))
        rua = Rua(10_000 + ep)
        s = estado(rua)
        while rua.tique < TIQUES:
            a = rng.randrange(5) if rng.random() < eps else max(range(5), key=lambda i: Q[s][i])
            r_antes = rua.r
            ev = rua.passo(a)
            if ev == "atravessou":
                rec = 10.0
            elif ev == "morreu":
                rec = -20.0
            else:
                rec = (rua.r - r_antes) * 1.0 - 0.05
            s2 = estado(rua)
            alvo = rec + (0 if ev else gama * max(Q[s2]))
            Q[s][a] += alfa * (alvo - Q[s][a])
            s = s2
        hist.append((ep, eps, rua.travessias, rua.mortes))
        if ep % 50 == 0 or ep == partidas - 1:
            log(f"partida {ep:4d}  explorando={eps:.2f}  travessias={rua.travessias:4d}  mortes={rua.mortes:4d}")
    return Q, hist


def bot_de(Q):
    def bot(rua):
        s = estado(rua)
        return max(range(5), key=lambda i: Q[s][i])
    bot.nome = "Q-learning (aprendeu sozinha)"
    return bot


def carregar():
    with open(ARQ_Q) as f:
        return bot_de(json.load(f))


if __name__ == "__main__":
    Q, hist = treinar()
    with open(ARQ_Q, "w") as f:
        json.dump(Q, f)
    with open(os.path.join(PASTA, "treino_galinha.csv"), "w") as f:
        f.write("partida,exploracao,travessias,mortes\n")
        for h in hist:
            f.write(",".join(str(x) for x in h) + "\n")
    print("Q salva em", ARQ_Q)
