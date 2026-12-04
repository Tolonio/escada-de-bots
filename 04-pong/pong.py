"""Pong de uma raquete só (squash): a bola quica nas paredes e a raquete,
na direita, precisa rebater. A cada rebatida a bola fica 4% mais rápida (até V_MAX_BOLA).

O que torna isso um problema de CONTROLE: a raquete tem massa.
O controlador não escolhe a posição, escolhe a ACELERAÇÃO (limitada a ±AMAX),
e existe atrito viscoso. A planta é um duplo integrador com amortecimento:
    v[k+1] = v[k] + u[k] - ATRITO*v[k]
    p[k+1] = p[k] + v[k+1]
"""
import math
import random

LARG, ALT = 600, 400
X_RAQUETE = LARG - 20
RAQ_H = 70
AMAX = 1.0
ATRITO = 0.08
BOLA_R = 6
V0 = 5.0
ACEL_BOLA = 1.04
V_MAX_BOLA = 16.0
MAX_REBATIDAS = 200


class Pong:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.p, self.v = ALT / 2, 0.0          # centro da raquete e velocidade
        self.x, self.y = 100.0, self.rng.uniform(50, ALT - 50)
        ang = self.rng.uniform(-0.8, 0.8)
        self.vel = V0
        self.vx, self.vy = V0 * math.cos(ang), V0 * math.sin(ang)
        self.rebatidas = 0
        self.vivo = True
        self.frame = 0

    def observar(self):
        return {"x": self.x, "y": self.y, "vx": self.vx, "vy": self.vy,
                "p": self.p, "v": self.v}

    def passo(self, u):
        if not self.vivo:
            return
        u = max(-AMAX, min(AMAX, float(u)))
        self.v += u - ATRITO * self.v
        self.p += self.v
        if self.p < RAQ_H / 2:
            self.p, self.v = RAQ_H / 2, 0.0
        elif self.p > ALT - RAQ_H / 2:
            self.p, self.v = ALT - RAQ_H / 2, 0.0

        self.x += self.vx
        self.y += self.vy
        if self.y < BOLA_R:
            self.y, self.vy = 2 * BOLA_R - self.y, -self.vy
        elif self.y > ALT - BOLA_R:
            self.y, self.vy = 2 * (ALT - BOLA_R) - self.y, -self.vy
        if self.x < BOLA_R:
            self.x, self.vx = 2 * BOLA_R - self.x, -self.vx
        if self.vx > 0 and self.x + BOLA_R >= X_RAQUETE:
            if abs(self.y - self.p) <= RAQ_H / 2 + BOLA_R:
                self.rebatidas += 1
                self.vel = min(V_MAX_BOLA, self.vel * ACEL_BOLA)
                # o ângulo de saída depende de onde a bola bateu (como no Pong)
                desvio = (self.y - self.p) / (RAQ_H / 2)
                ang = math.pi - desvio * 0.9 + self.rng.uniform(-0.15, 0.15)
                self.vx, self.vy = self.vel * math.cos(ang), self.vel * math.sin(ang)
                self.x = X_RAQUETE - BOLA_R
            else:
                self.vivo = False
        self.frame += 1


def prever_y(x, y, vx, vy, x_alvo=X_RAQUETE - BOLA_R):
    """Onde a bola vai cruzar x_alvo, considerando os quiques (modelo da bola)."""
    if vx <= 0:                              # indo para a esquerda: volta depois do quique
        dist = (x - BOLA_R) + (x_alvo - BOLA_R)
    else:
        dist = x_alvo - x
    t = dist / abs(vx)
    yy = y + vy * t
    altura = ALT - 2 * BOLA_R
    k = (yy - BOLA_R) % (2 * altura)
    return BOLA_R + (k if k <= altura else 2 * altura - k)


def jogar(bot, seed, max_reb=MAX_REBATIDAS):
    j = Pong(seed)
    while j.vivo and j.rebatidas < max_reb:
        j.passo(bot(j.observar()))
    return j.rebatidas
