"""Compara os bots em 50 mundos que nenhum deles viu no treino. Gera resultados_dino.csv."""
import os
import time

from dino import jogar_episodio, MAX_FRAMES
from bots import limiar_fixo, tempo_ate_colisao, modelo_fisico

N = 50


def main():
    bots = [limiar_fixo(80), limiar_fixo(110), tempo_ate_colisao(12), modelo_fisico()]
    try:
        from ml import carregar
        bots.append(carregar())
    except (OSError, ImportError):
        print("(rede_dino.json não encontrada: rode treinar_ml.bat ou python ml.py)")
    linhas = []
    print(f"{'bot':34s} {'média':>7s} {'pior':>6s} {'zerou':>7s}  tempo")
    for b in bots:
        t = time.time()
        r = [jogar_episodio(b, 90000 + s) for s in range(N)]
        z = sum(x >= MAX_FRAMES for x in r)
        dt = time.time() - t
        print(f"{b.nome:34s} {sum(r) / N:7.0f} {min(r):6d} {z:3d}/{N}  {dt:.1f}s")
        linhas.append(f"{b.nome};{sum(r) / N:.0f};{min(r)};{z};{N}")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados_dino.csv"), "w", encoding="utf-8") as f:
        f.write("bot;media_frames;pior_frames;zerou;mundos\n" + "\n".join(linhas) + "\n")


if __name__ == "__main__":
    main()
