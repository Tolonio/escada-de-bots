"""Compara os bots do 2048. Os de busca são lentos em Python, então jogam menos partidas.
Gera resultados_2048.csv."""
import os
import time

from jogo2048 import jogar
from bots import aleatorio, canto, guloso, monte_carlo, expectimax


def main():
    bots = [(aleatorio, 30), (canto, 30), (guloso, 30), (monte_carlo(20, 30), 3),
            (expectimax(1), 10), (expectimax(2), 3)]
    linhas = []
    print(f"{'bot':42s} {'pontos':>8s} {'jogadas':>8s}  peça máxima (por partida)")
    for b, n in bots:
        t = time.time()
        r = [jogar(b, 20000 + s) for s in range(n)]
        pts = sum(x[0] for x in r) / n
        jog = sum(x[2] for x in r) / n
        maiores = sorted((x[1] for x in r), reverse=True)
        chegou = sum(x[1] >= 2048 for x in r)
        print(f"{b.nome:42s} {pts:8.0f} {jog:8.0f}  {maiores}  ({time.time() - t:.0f}s)", flush=True)
        linhas.append(f"{b.nome};{pts:.0f};{jog:.0f};{max(maiores)};{chegou};{n}")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados_2048.csv"), "w", encoding="utf-8") as f:
        f.write("bot;pontos_medios;jogadas_medias;maior_peca;chegou_2048;partidas\n" + "\n".join(linhas) + "\n")


if __name__ == "__main__":
    main()
