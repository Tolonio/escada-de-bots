"""Clone simplificado do jogo do dinossauro do Chrome.

Vários dinossauros podem correr no MESMO mundo (mesmos obstáculos),
o que é útil para comparar bots lado a lado e para treinar uma população.

Unidades: pixels e frames (60 frames = 1 s de jogo).
Ações: 0 = nada, 1 = pular, 2 = abaixar (no ar: queda rápida).
"""
import random

FPS = 60
LARGURA = 900          # largura da tela (onde os obstáculos nascem)

# Dinossauro
DINO_X = 60
DINO_W, DINO_H = 40, 47
ABAIXADO_W, ABAIXADO_H = 55, 26
GRAVIDADE = 0.8
VEL_PULO = 13.0        # tempo no ar = 2*13/0.8 = 32.5 frames, altura máx ~105 px
QUEDA_RAPIDA = 2.0     # gravidade extra ao abaixar no ar

# Velocidade do mundo
V0, VMAX, ACEL = 6.0, 15.0, 0.001   # px/frame, aumenta a cada frame

# Pássaros: altura da parte de baixo do pássaro
PASSARO_BAIXO, PASSARO_MEIO, PASSARO_ALTO = 12, 35, 65
PASSARO_W, PASSARO_H = 46, 30
V_PASSAROS = 8.5       # pássaros só aparecem a partir desta velocidade

FOLGA = 3              # hitbox um pouco menor que o desenho (como no original)
MAX_FRAMES = 12000     # sobreviver isto (~3min20s) = "zerou"

NADA, PULAR, ABAIXAR = 0, 1, 2


class Obstaculo:
    __slots__ = ("x", "y", "w", "h", "tipo")

    def __init__(self, x, y, w, h, tipo):
        self.x, self.y, self.w, self.h, self.tipo = x, y, w, h, tipo


class Dino:
    __slots__ = ("y", "vy", "abaixado", "vivo", "frames")

    def __init__(self):
        self.y = 0.0
        self.vy = 0.0
        self.abaixado = False
        self.vivo = True
        self.frames = 0

    def no_chao(self):
        return self.y <= 0.0

    def caixa(self):
        if self.abaixado and self.no_chao():
            return DINO_X, self.y, ABAIXADO_W, ABAIXADO_H
        return DINO_X, self.y, DINO_W, DINO_H


class Mundo:
    def __init__(self, n_dinos=1, seed=None):
        self.rng = random.Random(seed)
        self.v = V0
        self.frame = 0
        self.obstaculos = []
        self.dinos = [Dino() for _ in range(n_dinos)]
        self.proximo_gap = 0.0

    # ---------- obstáculos ----------
    def _novo_obstaculo(self):
        r = self.rng
        if self.v >= V_PASSAROS and r.random() < 0.25:
            y = r.choice((PASSARO_BAIXO, PASSARO_MEIO, PASSARO_ALTO))
            ob = Obstaculo(LARGURA, y, PASSARO_W, PASSARO_H, "passaro")
        elif r.random() < 0.5:
            n = r.randint(1, 3)
            ob = Obstaculo(LARGURA, 0, 17 * n, 35, "cacto_peq")
        else:
            n = r.randint(1, 3 if self.v > 8 else 2)
            ob = Obstaculo(LARGURA, 0, 25 * n, 50, "cacto_grande")
        self.obstaculos.append(ob)
        gap_min = self.v * 26 + ob.w          # às vezes curto: exige pousar rápido
        self.proximo_gap = r.uniform(gap_min, gap_min * 1.8)

    # ---------- observação ----------
    def observar(self, i=0):
        """Medidas que um bot (ou um sensor) teria. Distâncias em px."""
        d = self.dinos[i]
        frente = [o for o in self.obstaculos if o.x + o.w > DINO_X]
        def info(o):
            if o is None:
                return LARGURA, 0, 0, 0
            return o.x - (DINO_X + DINO_W), o.w, o.h, o.y
        o1 = frente[0] if frente else None
        o2 = frente[1] if len(frente) > 1 else None
        dist, w, h, base = info(o1)
        dist2 = info(o2)[0]
        return {"dist": dist, "w": w, "h": h, "base": base, "dist2": dist2,
                "v": self.v, "y": d.y, "vy": d.vy}

    # ---------- passo de simulação ----------
    def passo(self, acoes):
        for d, a in zip(self.dinos, acoes):
            if not d.vivo:
                continue
            if d.no_chao():
                d.abaixado = (a == ABAIXAR)
                if a == PULAR:
                    d.vy = VEL_PULO
                    d.abaixado = False
            elif a == ABAIXAR:
                d.vy -= GRAVIDADE * QUEDA_RAPIDA
            d.y += d.vy
            d.vy -= GRAVIDADE
            if d.y <= 0.0:
                d.y, d.vy = 0.0, 0.0

        for o in self.obstaculos:
            o.x -= self.v
        self.obstaculos = [o for o in self.obstaculos if o.x + o.w > -20]
        if not self.obstaculos or self.obstaculos[-1].x + self.obstaculos[-1].w <= LARGURA - self.proximo_gap:
            self._novo_obstaculo()

        for d in self.dinos:
            if not d.vivo:
                continue
            dx, dy, dw, dh = d.caixa()
            for o in self.obstaculos:
                if (dx + FOLGA < o.x + o.w - FOLGA and o.x + FOLGA < dx + dw - FOLGA and
                        dy + FOLGA < o.y + o.h - FOLGA and o.y + FOLGA < dy + dh - FOLGA):
                    d.vivo = False
                    break
            if d.vivo:
                d.frames += 1

        self.v = min(VMAX, self.v + ACEL)
        self.frame += 1

    def algum_vivo(self):
        return any(d.vivo for d in self.dinos)


def jogar_episodio(bot, seed, max_frames=MAX_FRAMES):
    """Roda um bot sozinho até morrer ou zerar. Retorna frames sobrevividos."""
    m = Mundo(1, seed)
    while m.dinos[0].vivo and m.frame < max_frames:
        m.passo([bot(m.observar(0))])
    return m.dinos[0].frames
