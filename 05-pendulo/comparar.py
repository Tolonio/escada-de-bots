"""Compara os controladores do pêndulo em 20 partidas novas, com petelecos de
intensidade crescente. Gera resultados_pendulo.csv."""
import os

from pendulo import medir
from bots import liga_desliga, pd_angulo, pd_cascata, lqr

N = 20


def main():
    bots = [liga_desliga, pd_angulo(), pd_cascata(), lqr(), lqr((1, 1, 100, 10), 0.01)]
    try:
        from ml import carregar
        bots.append(carregar())
    except OSError:
        print("(rede_pendulo.json não encontrada: rode python ml.py)")
    linhas = []
    for pet in (0.6, 1.2, 1.8):
        print(f"\npeteleco de até {pet} rad/s")
        print(f"{'bot':44s} {'tempo':>6s} {'zerou':>6s} {'θ rms':>6s} {'|x| máx':>7s} {'F rms':>6s}")
        for b in bots:
            r = [medir(b, 40000 + s, peteleco=pet) for s in range(N)]
            m = {k: sum(x[k] for x in r) / N for k in r[0]}
            z = sum(x["tempo"] >= 59.99 for x in r)
            print(f"{b.nome:44s} {m['tempo']:5.1f}s {z:3d}/{N} {m['rms_teta_graus']:5.2f}° "
                  f"{m['x_max']:6.2f}m {m['forca_rms']:5.1f}N")
            linhas.append(f"{pet};{b.nome};{m['tempo']:.1f};{z};{m['rms_teta_graus']:.3f};{m['x_max']:.3f};{m['forca_rms']:.2f}")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados_pendulo.csv"), "w", encoding="utf-8") as f:
        f.write("peteleco;bot;tempo_medio_s;zerou;rms_teta_graus;x_max_m;forca_rms_N\n" + "\n".join(linhas) + "\n")


if __name__ == "__main__":
    main()
