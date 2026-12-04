"""2048 com tabuleiro em tupla de 16 expoentes (0 = vazio, 1 = 2, 2 = 4, 3 = 8 ...).

Os movimentos de cada linha são pré-calculados numa tabela (65 536 linhas possíveis),
o que deixa a simulação rápida o bastante para os bots de busca.
Movimentos: 0 cima, 1 baixo, 2 esquerda, 3 direita.
"""
import random

CIMA, BAIXO, ESQ, DIR = range(4)
NOMES = ["cima", "baixo", "esquerda", "direita"]


def _mover_linha_esq(linha):
    vals = [v for v in linha if v]
    saida, pontos, i = [], 0, 0
    while i < len(vals):
        if i + 1 < len(vals) and vals[i] == vals[i + 1] and vals[i] < 15:
            saida.append(vals[i] + 1)
            pontos += 1 << (vals[i] + 1)
            i += 2
        else:
            saida.append(vals[i])
            i += 1
    saida += [0] * (4 - len(saida))
    return tuple(saida), pontos


TAB_ESQ = {}
for n in range(1 << 16):
    linha = ((n >> 12) & 15, (n >> 8) & 15, (n >> 4) & 15, n & 15)
    TAB_ESQ[linha] = _mover_linha_esq(linha)

LINHAS = [[4 * r + c for c in range(4)] for r in range(4)]
COLUNAS = [[4 * r + c for r in range(4)] for c in range(4)]
# para cada direção: listas de índices, na ordem em que "deslizam para o começo"
ORDENS = {ESQ: LINHAS, DIR: [l[::-1] for l in LINHAS],
          CIMA: COLUNAS, BAIXO: [c[::-1] for c in COLUNAS]}


def mover(tab, d):
    """Retorna (novo_tabuleiro, pontos) ou (None, 0) se o movimento não muda nada."""
    novo = list(tab)
    pontos = 0
    for idx in ORDENS[d]:
        linha = tuple(tab[i] for i in idx)
        res, p = TAB_ESQ[linha]
        pontos += p
        for i, v in zip(idx, res):
            novo[i] = v
    novo = tuple(novo)
    return (None, 0) if novo == tab else (novo, pontos)


def vazios(tab):
    return [i for i, v in enumerate(tab) if v == 0]


def colocar_peca(tab, rng):
    vs = vazios(tab)
    i = rng.choice(vs)
    t = list(tab)
    t[i] = 1 if rng.random() < 0.9 else 2
    return tuple(t)


def movimentos_validos(tab):
    return [d for d in range(4) if mover(tab, d)[0] is not None]


class Jogo:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.tab = colocar_peca(colocar_peca((0,) * 16, self.rng), self.rng)
        self.pontos = 0
        self.jogadas = 0

    def acabou(self):
        return not movimentos_validos(self.tab)

    def passo(self, d):
        novo, p = mover(self.tab, d)
        if novo is None:
            return False
        self.tab = colocar_peca(novo, self.rng)
        self.pontos += p
        self.jogadas += 1
        return True

    def maior(self):
        return 1 << max(self.tab)


def jogar(bot, seed, max_jogadas=100_000):
    j = Jogo(seed)
    while not j.acabou() and j.jogadas < max_jogadas:
        d = bot(j.tab, j.rng)
        if not j.passo(d):                          # bot escolheu algo inválido
            j.passo(movimentos_validos(j.tab)[0])
    return j.pontos, j.maior(), j.jogadas


def mostrar(tab):
    for r in range(4):
        print(" ".join(f"{(1 << v) if v else '.':>5}" for v in tab[4 * r:4 * r + 4]))
