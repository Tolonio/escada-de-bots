"""Compara os controladores do Flappy em 20 mundos novos. Gera resultados_flappy.csv."""
import os
import time

from flappy import jogar, MAX_CANOS
from bots import liga_desliga, pd, preditivo

N = 20


def main():
    bots = [liga_desliga, pd(1.0, 0.5), pd(1.0, 1.0), pd(1.0, 2.0), preditivo(40)]
    try:
        from ml import carregar
        bots.append(carregar())
    except OSError:
        print("(rede_flappy.json não encontrada: rode python ml.py)")
    linhas = []
    print(f"{'bot':42s} {'média':>6s} {'pior':>5s} {'zerou':>6s}  tempo")
    for b in bots:
        t = time.time()
        r = [jogar(b, 80000 + s) for s in range(N)]
        z = sum(x >= MAX_CANOS for x in r)
        print(f"{b.nome:42s} {sum(r) / N:6.1f} {min(r):5d} {z:3d}/{N}  {time.time() - t:.1f}s", flush=True)
        linhas.append(f"{b.nome};{sum(r) / N:.1f};{min(r)};{z};{N}")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados_flappy.csv"), "w", encoding="utf-8") as f:
        f.write("bot;canos_media;pior;zerou;mundos\n" + "\n".join(linhas) + "\n")


if __name__ == "__main__":
    main()
