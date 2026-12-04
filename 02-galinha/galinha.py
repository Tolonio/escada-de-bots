"""Galinha atravessando a rua (estilo Frogger / Crossy Road), em grade.

- Grade de 11 colunas. Linha 0 = calçada de partida, última linha = chegada.
- No meio, faixas de carros: cada faixa tem uma velocidade e um sentido fixos.
- A cada "tique" a galinha escolhe: 0 ficar, 1 cima, 2 baixo, 3 esquerda, 4 direita.
- Atravessou: ganha 1 ponto e o próximo nível é mais rápido (+8%, até 2,2x).
- Atropelada: volta para a calçada e conta 1 morte.

O movimento dos carros é determinístico, então dá para PREVER onde eles estarão.
Os bots usam isso de jeitos diferentes (ver bots.py).
"""
import random

COLS = 11
LINHAS = 10                 # 0 = partida, 9 = chegada
VOLTA = COLS + 8            # comprimento do "loop" de cada faixa (carros reaparecem)
MARGEM = 0.15               # hitbox um pouco menor que a célula
TIQUES = 2000               # duração de uma partida
FICAR, CIMA, BAIXO, ESQ, DIR = range(5)
MOVS = {FICAR: (0, 0), CIMA: (1, 0), BAIXO: (-1, 0), ESQ: (0, -1), DIR: (0, 1)}


class Faixa:
    def __init__(self, rng, fator):
        self.v = rng.uniform(0.15, 0.45) * fator * rng.choice((-1, 1))
        self.carros = []           # (x0, comprimento)
        x = rng.uniform(0, 2)
        while x < VOLTA - 3:
            comp = rng.choice((1, 1, 2, 3))
            self.carros.append((x, comp))
            x += comp + rng.uniform(2.0, 5.0)

    def ocupado(self, c, t):
        for x0, comp in self.carros:
            x = (x0 + self.v * t) % VOLTA
            for o in (-VOLTA, 0, VOLTA):
                if x + o + MARGEM < c + 1 and c < x + o + comp - MARGEM:
                    return True
        return False


class Rua:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.nivel = 0
        self.travessias = 0
        self.mortes = 0
        self.tique = 0            # tique total da partida
        self._novo_nivel()

    def _novo_nivel(self):
        fator = min(1.08 ** self.nivel, 2.2)   # velocidade máxima ~1 célula/tique
        self.faixas = {}
        for r in range(1, LINHAS - 1):
            if self.rng.random() < 0.85:          # às vezes uma faixa de grama
                self.faixas[r] = Faixa(self.rng, fator)
        self.t = 0                # tempo dentro do nível (usado pelos carros)
        self.r, self.c = 0, COLS // 2

    # ---- modelo do mundo (o que um bot "preditivo" pode consultar) ----
    def ocupado(self, r, c, t):
        f = self.faixas.get(r)
        return f is not None and f.ocupado(c, t)

    def passo(self, a):
        dr, dc = MOVS[a]
        self.r = min(LINHAS - 1, max(0, self.r + dr))
        self.c = min(COLS - 1, max(0, self.c + dc))
        self.t += 1
        self.tique += 1
        if self.r == LINHAS - 1:
            self.travessias += 1
            self.nivel += 1
            self._novo_nivel()
            return "atravessou"
        if self.ocupado(self.r, self.c, self.t):
            self.mortes += 1
            self.r, self.c = 0, COLS // 2
            return "morreu"
        return None


def jogar_partida(bot, seed, tiques=TIQUES):
    rua = Rua(seed)
    while rua.tique < tiques:
        rua.passo(bot(rua))
    return rua.travessias, rua.mortes
