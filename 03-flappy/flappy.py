"""Flappy Bird simplificado.

O pássaro só tem UM atuador, e ele é binário: bater a asa (vy = +BATIDA) ou não.
Isso o torna um bom exemplo de controle com atuador liga-desliga, parecido com
um PWM: o controlador decide QUANDO dar o pulso.

Coordenadas: y para cima, chão em 0, teto em ALTURA. 1 passo = 1 frame.
"""
import random

ALTURA = 400
X_PASSARO = 80
RAIO = 11
GRAV = 0.45
BATIDA = 6.5
VY_MIN = -10
CANO_W = 52
VAO = 120                   # altura do vão no início (vai fechando)
VAO_MIN = 76                # ...até este valor
FECHA = 0.2                 # px a menos por cano
ESPACO = 200               # distância entre canos
VEL = 3.5
MAX_CANOS = 300             # passar 300 canos = "zerou"


class Cano:
    __slots__ = ("x", "centro", "contado", "vao")

    def __init__(self, x, centro, vao):
        self.x, self.centro, self.contado, self.vao = x, centro, False, vao


class Flappy:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.y, self.vy = ALTURA / 2, 0.0
        self.vivo = True
        self.pontos = 0
        self.frame = 0
        self.canos = []
        self.n_canos = 0
        c = ALTURA / 2
        x = 400
        for _ in range(4):
            c = self._novo_centro(c)
            self.canos.append(self._cano(x, c))
            x += ESPACO

    def _cano(self, x, centro):
        vao = max(VAO_MIN, VAO - FECHA * self.n_canos)
        self.n_canos += 1
        return Cano(x, centro, vao)

    def _novo_centro(self, anterior):
        m = VAO_MIN / 2 + 40
        return min(ALTURA - m, max(m, anterior + self.rng.uniform(-130, 130)))

    def proximo_cano(self):
        for c in self.canos:
            if c.x + CANO_W > X_PASSARO - RAIO:
                return c
        return self.canos[-1]

    def observar(self):
        c = self.proximo_cano()
        i = self.canos.index(c)
        c2 = self.canos[i + 1] if i + 1 < len(self.canos) else c
        return {"y": self.y, "vy": self.vy, "dx": c.x - X_PASSARO, "centro": c.centro,
                "centro2": c2.centro, "vao": c.vao, "jogo": self}

    def passo(self, bater):
        if not self.vivo:
            return
        if bater:
            self.vy = BATIDA
        self.vy = max(VY_MIN, self.vy - GRAV)
        self.y += self.vy
        for c in self.canos:
            c.x -= VEL
        if self.canos[0].x + CANO_W < 0:
            self.canos.pop(0)
            self.canos.append(self._cano(self.canos[-1].x + ESPACO, self._novo_centro(self.canos[-1].centro)))
        self.frame += 1
        if colide(self.y, self.canos):
            self.vivo = False
            return
        for c in self.canos:
            if not c.contado and c.x + CANO_W < X_PASSARO - RAIO:
                c.contado = True
                self.pontos += 1


def colide(y, canos, dx=0.0):
    if y - RAIO < 0 or y + RAIO > ALTURA:
        return True
    for c in canos:
        x = c.x - dx
        if x < X_PASSARO + RAIO and X_PASSARO - RAIO < x + CANO_W:
            if y - RAIO < c.centro - c.vao / 2 or y + RAIO > c.centro + c.vao / 2:
                return True
    return False


def jogar(bot, seed, max_canos=MAX_CANOS):
    j = Flappy(seed)
    while j.vivo and j.pontos < max_canos:
        j.passo(bot(j.observar()))
    return j.pontos
