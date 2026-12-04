"""Controladores para o pêndulo invertido, em ordem de sofisticação.

1. liga_desliga : empurra com força máxima para o lado em que a haste está caindo.
                  Segura a haste por um tempo, mas o carrinho dispara e sai do trilho.
2. pd_angulo    : F = Kp*theta + Kd*dtheta. Equilibra bem, mas ignora a posição:
                  qualquer perturbação deixa o carrinho "andando" até a borda.
3. pd_cascata   : soma uma malha de posição: F = Kp*theta + Kd*dtheta + Kx*x + Kv*dx.
                  Atenção ao sinal: para trazer o carrinho para a esquerda, primeiro
                  ele precisa ir para a DIREITA (inclinar a haste) — fase não mínima.
4. lqr          : ganhos ótimos calculados pelo regulador linear quadrático, a partir do
                  modelo linearizado (equação de Riccati discreta resolvida por iteração).
5. rede neural  : ver ml.py
"""
import numpy as np

from pendulo import FMAX, DT, modelo_linear


def liga_desliga(o):
    return FMAX if o["teta"] + 0.1 * o["dteta"] > 0 else -FMAX
liga_desliga.nome = "liga-desliga (bang-bang)"


def pd_angulo(kp=60.0, kd=10.0):
    def bot(o):
        return kp * o["teta"] + kd * o["dteta"]
    bot.nome = f"PD só no ângulo (Kp={kp:g}, Kd={kd:g})"
    return bot


def pd_cascata(kp=60.0, kd=12.0, kx=1.5, kv=3.0):
    def bot(o):
        return kp * o["teta"] + kd * o["dteta"] + kx * o["x"] + kv * o["dx"]
    bot.nome = "PD ângulo + PD posição"
    return bot


def ganhos_lqr(Q=(1.0, 1.0, 10.0, 1.0), R=0.01, iteracoes=5000):
    A, B = map(np.array, modelo_linear())
    Ad = np.eye(4) + A * DT             # discretização de Euler (igual à simulação)
    Bd = B * DT
    Qm, Rm = np.diag(Q), np.array([[R]])
    P = Qm.copy()
    for _ in range(iteracoes):
        K = np.linalg.solve(Rm + Bd.T @ P @ Bd, Bd.T @ P @ Ad)
        P = Qm + Ad.T @ P @ (Ad - Bd @ K)
    return K.ravel()                    # F = -K s


def lqr(Q=(1.0, 1.0, 10.0, 1.0), R=0.01):
    K = ganhos_lqr(Q, R)

    def bot(o):
        s = np.array([o["x"], o["dx"], o["teta"], o["dteta"]])
        return float(-K @ s)
    bot.nome = f"LQR (Q={tuple(Q)}, R={R})"
    bot.K = K
    return bot
