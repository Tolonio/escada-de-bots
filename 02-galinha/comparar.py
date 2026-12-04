"""Compara os bots da galinha em 20 partidas novas. Gera resultados_galinha.csv."""
import os
import time

from galinha import jogar_partida
from bots import so_sobe, reativo, planejador

N = 20


def main():
    bots = [so_sobe, reativo, planejador(30)]
    try:
        from ql import carregar
        bots.append(carregar())
    except OSError:
        print("(q_galinha.json não encontrada: rode python ql.py)")
    linhas = []
    print(f"{'bot':32s} {'travessias':>10s} {'mortes':>7s}  tempo")
    for b in bots:
        t = time.time()
        r = [jogar_partida(b, 70000 + s) for s in range(N)]
        tr = sum(x for x, _ in r) / N
        mo = sum(y for _, y in r) / N
        print(f"{b.nome:32s} {tr:10.1f} {mo:7.1f}  {time.time() - t:.1f}s")
        linhas.append(f"{b.nome};{tr:.1f};{mo:.1f};{N}")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados_galinha.csv"), "w", encoding="utf-8") as f:
        f.write("bot;travessias_media;mortes_media;partidas\n" + "\n".join(linhas) + "\n")


if __name__ == "__main__":
    main()
