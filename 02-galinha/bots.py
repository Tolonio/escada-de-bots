"""Bots para a galinha, do mais burro ao mais esperto.

1. so_sobe      : sempre para cima. Linha de base (quantas vezes a sorte basta?).
2. reativo      : olha só UM tique à frente. Sobe se a célula de cima estará livre;
                  senão fica, ou foge para o lado/baixo se ficar for perigoso.
                  É um controle "liga-desliga" baseado só no presente.
3. planejador   : usa o modelo dos carros para prever o futuro e faz uma busca em
                  largura no espaço-tempo (linha, coluna, tique) até a chegada.
                  Executa só o 1º movimento e replaneja no tique seguinte:
                  é a ideia do controle preditivo (MPC, horizonte móvel).
4. q_learning   : ver ql.py (aprende por tentativa e erro, sem modelo).
"""
from collections import deque

from galinha import LINHAS, COLS, MOVS, FICAR, CIMA, BAIXO, ESQ, DIR


def livre(rua, r, c, t):
    return 0 <= c < COLS and 0 <= r < LINHAS and not rua.ocupado(r, c, t)


def so_sobe(rua):
    return CIMA
so_sobe.nome = "só sobe"


def reativo(rua):
    r, c, t1 = rua.r, rua.c, rua.t + 1
    if livre(rua, r + 1, c, t1):
        return CIMA
    if livre(rua, r, c, t1):
        return FICAR
    for a in (ESQ, DIR, BAIXO):
        dr, dc = MOVS[a]
        if livre(rua, r + dr, c + dc, t1):
            return a
    return FICAR
reativo.nome = "reativo (1 tique)"


def planejador(horizonte=40):
    ordem = (CIMA, FICAR, ESQ, DIR, BAIXO)

    def bot(rua):
        inicio = (rua.r, rua.c, 0)
        vistos = {inicio}
        fila = deque([(inicio, None)])
        melhor = (rua.r, None)       # se não achar caminho: vá o mais alto possível
        while fila:
            (r, c, k), primeira = fila.popleft()
            if k >= horizonte:
                continue
            t = rua.t + k + 1
            for a in ordem:
                dr, dc = MOVS[a]
                nr, nc = min(LINHAS - 1, max(0, r + dr)), c + dc
                if not (0 <= nc < COLS):
                    continue
                p = primeira if primeira is not None else a
                if nr == LINHAS - 1:
                    return p                       # caminho mais curto até a chegada
                if rua.ocupado(nr, nc, t):
                    continue
                est = (nr, nc, k + 1)
                if est in vistos:
                    continue
                vistos.add(est)
                if nr > melhor[0]:
                    melhor = (nr, p)
                fila.append((est, p))
        return melhor[1] if melhor[1] is not None else reativo(rua)
    bot.nome = f"planejador (horizonte {horizonte})"
    return bot
