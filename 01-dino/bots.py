"""Bots de controle para o dinossauro.

1. limiar_fixo   : pula quando o obstáculo chega a uma distância fixa D.
                   Simples, mas não leva em conta a velocidade -> falha quando o jogo acelera.
2. modelo_fisico : "feedforward" baseado no modelo. Sabe que o pulo dura T = 2*V/g frames
                   e escolhe o instante para que o topo do pulo fique no meio do obstáculo:
                       d_pulo = v*T/2 - (w + W_dino)/2
                   Para pássaros no meio: abaixa. Pássaros altos: ignora.
                   Depois de passar o obstáculo, usa queda rápida para pousar mais cedo.
3. rede neural   : ver ml.py (aprende sozinha, sem saber a física).
"""
from dino import (DINO_H, ABAIXADO_H, DINO_W, VEL_PULO, GRAVIDADE,
                  NADA, PULAR, ABAIXAR)

T_AR = 2 * VEL_PULO / GRAVIDADE   # frames no ar


def limiar_fixo(D=110):
    def bot(o):
        if o["base"] >= DINO_H:            # passa por baixo
            return NADA
        if o["base"] > ABAIXADO_H and o["dist"] < 60:
            return ABAIXAR
        if 0 < o["dist"] < D and o["y"] == 0:
            return PULAR
        return NADA
    bot.nome = f"limiar fixo (D={D})"
    return bot


def tempo_ate_colisao(tau=14):
    """Pula quando o tempo até bater (dist / v) fica menor que tau frames.
    Corrige o limiar fixo levando a velocidade em conta, mas ignora a largura."""
    def bot(o):
        if o["base"] >= DINO_H:
            return NADA
        if o["base"] > ABAIXADO_H:
            return ABAIXAR if o["dist"] < o["v"] * 6 else NADA
        if o["y"] == 0 and 0 < o["dist"] / o["v"] < tau:
            return PULAR
        return NADA
    bot.nome = f"tempo até colisão (tau={tau})"
    return bot


def modelo_fisico(ganho=1.0, queda_rapida=True):
    def bot(o):
        v, dist, w = o["v"], o["dist"], o["w"]
        if o["base"] >= DINO_H:                       # pássaro alto
            return NADA
        if o["base"] > ABAIXADO_H:                    # pássaro no meio -> abaixa
            return ABAIXAR if dist < v * 6 else NADA
        if o["y"] == 0:
            d_pulo = ganho * v * T_AR / 2 - (w + DINO_W) / 2
            if dist <= d_pulo:
                return PULAR
            return NADA
        # no ar: se já passou do obstáculo e o próximo está perto, desce rápido
        # (o sensor já aponta para o PRÓXIMO obstáculo quando dist > 0 descendo)
        if queda_rapida and dist > 0 and o["vy"] < 0:
            return ABAIXAR
        return NADA
    bot.nome = f"modelo físico (ganho={ganho})"
    return bot
