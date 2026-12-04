"""Controladores para o Flappy.

Referência (setpoint): o centro do vão do próximo cano, um pouco abaixo
(a batida de asa joga o pássaro para cima, então mirar baixo dá margem).

1. liga_desliga : bate a asa sempre que está abaixo da referência. (bang-bang)
2. pd           : u = Kp*erro + Kd*d(erro)/dt ; bate a asa quando u > 0.
                  O termo D (que aqui é -vy) antecipa: se já está subindo rápido,
                  não bate, evitando o "overshoot" que bate no cano de cima.
3. preditivo    : usa o modelo (gravidade, batida, canos) para simular o futuro:
                  só deixa de bater a asa se ainda existir um futuro sem batida.
4. rede neural  : ver ml.py.
"""
from flappy import GRAV, BATIDA, VY_MIN, VEL, colide, CANO_W, X_PASSARO, RAIO

OFFSET = 15


def referencia(o):
    # o sensor já troca para o próximo cano quando o pássaro sai do atual
    return o["centro"] - OFFSET


def liga_desliga(o):
    return o["y"] < referencia(o)
liga_desliga.nome = "liga-desliga (bang-bang)"


def pd(kp=1.0, kd=6.0):
    def bot(o):
        erro = referencia(o) - o["y"]
        derro = -o["vy"]                       # referência quase parada -> d(erro)/dt = -vy
        return kp * erro + kd * derro > 0
    bot.nome = f"PD (Kp={kp}, Kd={kd})"
    return bot


def preditivo(horizonte=60):
    """Busca em profundidade no futuro: existe alguma sequência de batidas que
    sobrevive `horizonte` frames se eu NÃO bater agora? Se sim, não bate; senão, bate.
    Estados já visitados (frame, y, vy) são podados -> rápido."""
    def bot(o):
        canos = o["jogo"].canos
        vistos = set()

        def vive(k, y, vy, bater):
            if bater:
                vy = BATIDA
            vy = max(VY_MIN, vy - GRAV)
            y += vy
            if colide(y, canos, dx=VEL * (k + 1)):
                return False
            if k + 1 >= horizonte:
                return True
            chave = (k, int(y) // 2, round(vy))
            if chave in vistos:
                return False
            vistos.add(chave)
            return vive(k + 1, y, vy, False) or vive(k + 1, y, vy, True)

        return not vive(0, o["y"], o["vy"], False)
    bot.nome = f"preditivo / busca no futuro ({horizonte} frames)"
    return bot
