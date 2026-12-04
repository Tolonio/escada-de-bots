"""Bots para o 2048: aqui não é controle, é ESTRATÉGIA (decisão sob incerteza,
porque a peça nova nasce num lugar aleatório).

1. aleatorio    : qualquer movimento válido. Linha de base.
2. canto        : regra fixa de humano: prefere baixo, depois esquerda, depois direita,
                  e só sobe em último caso. Mantém o maior número no canto.
3. guloso       : olha 1 jogada à frente e escolhe a que mais pontua agora.
4. monte_carlo  : para cada movimento, joga N partidas aleatórias até o fim e
                  escolhe o que, em média, foi mais longe. Não usa conhecimento do jogo.
5. expectimax   : árvore de busca. Nos nós do jogador escolhe o MÁXIMO; nos nós do
                  acaso faz a MÉDIA ponderada (90% sai 2, 10% sai 4). Folhas avaliadas
                  por uma heurística (casas vazias, monotonicidade, maior no canto).
"""
import random

from jogo2048 import mover, movimentos_validos, vazios, BAIXO, ESQ, DIR, CIMA


def aleatorio(tab, rng):
    return rng.choice(movimentos_validos(tab))
aleatorio.nome = "aleatório"


def canto(tab, rng):
    for d in (BAIXO, ESQ, DIR, CIMA):
        if mover(tab, d)[0] is not None:
            return d
canto.nome = "regra do canto"


def guloso(tab, rng):
    melhor, md = -1, None
    for d in (BAIXO, ESQ, DIR, CIMA):
        novo, p = mover(tab, d)
        if novo is not None and p + len(vazios(novo)) * 0.1 > melhor:
            melhor, md = p + len(vazios(novo)) * 0.1, d
    return md
guloso.nome = "guloso (1 jogada)"


def monte_carlo(n=30, prof=40):
    def bot(tab, rng):
        melhor, md = -1, None
        for d in movimentos_validos(tab):
            total = 0
            for _ in range(n):
                t, p = mover(tab, d)
                pontos = p
                for _ in range(prof):
                    vs = vazios(t)
                    if not vs:
                        break
                    i = rng.choice(vs)
                    t = t[:i] + ((1 if rng.random() < 0.9 else 2),) + t[i + 1:]
                    ms = movimentos_validos(t)
                    if not ms:
                        break
                    t, q = mover(t, rng.choice(ms))
                    pontos += q
                total += pontos
            if total > melhor:
                melhor, md = total, d
        return md
    bot.nome = f"Monte Carlo ({n} simulações x {prof} jogadas)"
    return bot


# ---------- expectimax ----------
PESOS = [  # "cobra": incentiva os números grandes em fila, terminando no canto
    [15, 14, 13, 12], [8, 9, 10, 11], [7, 6, 5, 4], [0, 1, 2, 3]]
PESO_CASA = [0] * 16
for r in range(4):
    for c in range(4):
        PESO_CASA[4 * (3 - r) + c] = 4 ** (PESOS[r][c] / 3)   # canto inferior esquerdo = maior


def avaliar(tab):
    s = sum((1 << v) * PESO_CASA[i] for i, v in enumerate(tab) if v)
    return s + 2000 * tab.count(0)


def expectimax(prof=2):
    cache = {}

    def valor_acaso(tab, p):
        vs = vazios(tab)
        if not vs:
            return avaliar(tab)
        if len(vs) > 6 and p > 1:         # muitas casas vazias: amostra para ficar rápido
            vs = vs[::2]
        total = 0.0
        for i in vs:
            for v, prob in ((1, 0.9), (2, 0.1)):
                t = tab[:i] + (v,) + tab[i + 1:]
                total += prob * valor_jogador(t, p - 1)
        return total / len(vs)

    def valor_jogador(tab, p):
        if p == 0:
            return avaliar(tab)
        chave = (tab, p)
        if chave in cache:
            return cache[chave]
        melhor = 0.0
        for d in range(4):
            novo, _ = mover(tab, d)
            if novo is not None:
                melhor = max(melhor, valor_acaso(novo, p))
        cache[chave] = melhor
        return melhor

    def bot(tab, rng):
        if len(cache) > 200_000:
            cache.clear()
        p = prof + (1 if tab.count(0) < 4 else 0)     # pensa mais quando está apertado
        melhor, md = -1.0, None
        for d in range(4):
            novo, _ = mover(tab, d)
            if novo is not None:
                v = valor_acaso(novo, p)
                if v > melhor:
                    melhor, md = v, d
        return md
    bot.nome = f"expectimax (profundidade {prof})"
    return bot
