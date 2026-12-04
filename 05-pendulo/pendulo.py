"""Pêndulo invertido sobre carrinho (o clássico "CartPole").

Mesmo problema do robô equilibrista, só que em 1D: empurrar o carrinho
para manter a haste em pé, sem sair do trilho.

Física (Barto, Sutton & Anderson, 1983), integração de Euler com dt = 0,02 s.
Estado: x (m), dx, theta (rad, 0 = em pé, positivo = caindo para a direita), dtheta.
Atuador: força F no carrinho, saturada em ±FMAX.
Falha: |theta| > 12° ou |x| > 2,4 m.
Para ficar interessante, a cada ~3 s alguém dá um "peteleco" aleatório na haste.
"""
import math
import random

G = 9.8
M_CARRO, M_HASTE = 1.0, 0.1
L = 0.5                    # metade do comprimento da haste
FMAX = 10.0
DT = 0.02
TETA_MAX = 12 * math.pi / 180
X_MAX = 2.4
PASSOS = 3000              # 60 s
PETELECO = 0.6             # rad/s de perturbação em dtheta


class Pendulo:
    def __init__(self, seed=None, perturbacoes=True):
        self.rng = random.Random(seed)
        r = self.rng.uniform
        self.s = [r(-0.05, 0.05), r(-0.05, 0.05), r(-0.05, 0.05), r(-0.05, 0.05)]
        self.passos = 0
        self.vivo = True
        self.perturbacoes = perturbacoes
        self.prox_peteleco = self.rng.randint(100, 200)

    def observar(self):
        x, dx, t, dt = self.s
        return {"x": x, "dx": dx, "teta": t, "dteta": dt}

    def passo(self, F):
        if not self.vivo:
            return
        F = max(-FMAX, min(FMAX, float(F)))
        x, dx, t, dt = self.s
        mt = M_CARRO + M_HASTE
        c, s = math.cos(t), math.sin(t)
        temp = (F + M_HASTE * L * dt * dt * s) / mt
        ddt = (G * s - c * temp) / (L * (4 / 3 - M_HASTE * c * c / mt))
        ddx = temp - M_HASTE * L * ddt * c / mt
        x, dx = x + DT * dx, dx + DT * ddx
        t, dt = t + DT * dt, dt + DT * ddt
        self.passos += 1
        if self.perturbacoes and self.passos == self.prox_peteleco:
            dt += self.rng.choice((-1, 1)) * PETELECO * self.rng.uniform(0.5, 1.0)
            self.prox_peteleco += self.rng.randint(100, 200)
        self.s = [x, dx, t, dt]
        if abs(t) > TETA_MAX or abs(x) > X_MAX:
            self.vivo = False


def modelo_linear():
    """Linearização em torno de theta = 0: ds/dt = A s + B F."""
    mt = M_CARRO + M_HASTE
    den = L * (4 / 3 - M_HASTE / mt)
    a_tt = G / den                       # d(ddtheta)/d(theta)
    b_t = -1 / (mt * den)                # d(ddtheta)/dF
    a_xt = -M_HASTE * L * a_tt / mt      # d(ddx)/d(theta)
    b_x = 1 / mt - M_HASTE * L * b_t / mt
    A = [[0, 1, 0, 0], [0, 0, a_xt, 0], [0, 0, 0, 1], [0, 0, a_tt, 0]]
    B = [[0], [b_x], [0], [b_t]]
    return A, B


def jogar(bot, seed, passos=PASSOS):
    p = Pendulo(seed)
    while p.vivo and p.passos < passos:
        p.passo(bot(p.observar()))
    return p.passos * DT                 # segundos equilibrado


def medir(bot, seed, passos=PASSOS, peteleco=None):
    """Tempo equilibrado + medidas de qualidade do controle."""
    global PETELECO
    antigo = PETELECO
    if peteleco is not None:
        PETELECO = peteleco
    p = Pendulo(seed)
    soma_t2 = soma_f2 = 0.0
    x_max = 0.0
    try:
        while p.vivo and p.passos < passos:
            F = max(-FMAX, min(FMAX, float(bot(p.observar()))))
            p.passo(F)
            soma_t2 += p.s[2] ** 2
            soma_f2 += F * F
            x_max = max(x_max, abs(p.s[0]))
    finally:
        PETELECO = antigo
    n = max(1, p.passos)
    return {"tempo": p.passos * DT, "rms_teta_graus": math.degrees(math.sqrt(soma_t2 / n)),
            "x_max": x_max, "forca_rms": math.sqrt(soma_f2 / n)}
