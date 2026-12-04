"""Compara os controladores da raquete em 20 partidas novas. Gera resultados_pong.csv."""
import os
import time

from pong import jogar, MAX_REBATIDAS
from bots import p, pd, pid, pd_preditivo, tempo_minimo

N = 20


def main():
    bots = [p(0.05), pd(0.2, 1.0), pid(0.2, 1.0, 0.0005), pd_preditivo(0.1, 0.8), tempo_minimo()]
    try:
        from ml import carregar
        bots.append(carregar())
    except OSError:
        print("(rede_pong.json não encontrada: rode python ml.py)")
    linhas = []
    print(f"{'bot':45s} {'média':>6s} {'pior':>5s} {'zerou':>6s}")
    for b in bots:
        r = [jogar(b, 60000 + s) for s in range(N)]
        z = sum(x >= MAX_REBATIDAS for x in r)
        print(f"{b.nome:45s} {sum(r) / N:6.1f} {min(r):5d} {z:3d}/{N}")
        linhas.append(f"{b.nome};{sum(r) / N:.1f};{min(r)};{z};{N}")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados_pong.csv"), "w", encoding="utf-8") as f:
        f.write("bot;rebatidas_media;pior;zerou;partidas\n" + "\n".join(linhas) + "\n")


if __name__ == "__main__":
    main()
