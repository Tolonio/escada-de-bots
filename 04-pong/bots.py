"""Controladores para a raquete (entrada = aceleração, saturada em ±AMAX).

Seguidores (referência = altura ATUAL da bola):
1. P    : u = Kp*e                      -> oscila (duplo integrador com pouco atrito)
2. PD   : u = Kp*e - Kd*v               -> amortece, mas sempre chega atrasado
3. PID  : PD + Ki*∫e                    -> o integral quase não ajuda: o erro é de atraso, não de regime

Preditivos (referência = onde a bola VAI chegar, calculado com o modelo da bola):
4. PD + predição (feedforward da trajetória) -> a raquete chega antes da bola
5. tempo mínimo: acelera no máximo e freia no ponto certo (bang-bang ótimo do duplo integrador)

6. rede neural: ver ml.py
"""
from pong import prever_y, AMAX, ATRITO


def p(kp=0.05):
    def bot(o):
        return kp * (o["y"] - o["p"])
    bot.nome = f"P seguidor (Kp={kp})"
    return bot


def pd(kp=0.05, kd=0.5):
    def bot(o):
        return kp * (o["y"] - o["p"]) - kd * o["v"]
    bot.nome = f"PD seguidor (Kp={kp}, Kd={kd})"
    return bot


def pid(kp=0.05, kd=0.5, ki=0.0005):
    estado = {"i": 0.0}

    def bot(o):
        e = o["y"] - o["p"]
        estado["i"] = max(-2000, min(2000, estado["i"] + e))   # anti-windup simples
        return kp * e - kd * o["v"] + ki * estado["i"]
    bot.nome = f"PID seguidor (Ki={ki})"
    return bot


def pd_preditivo(kp=0.05, kd=0.5):
    def bot(o):
        alvo = prever_y(o["x"], o["y"], o["vx"], o["vy"])
        return kp * (alvo - o["p"]) - kd * o["v"]
    bot.nome = f"PD + predição (Kp={kp}, Kd={kd})"
    return bot


def tempo_minimo():
    """Para um duplo integrador, o controle de tempo mínimo é bang-bang:
    acelera tudo até o ponto em que, freando no máximo, para exatamente no alvo."""
    def bot(o):
        alvo = prever_y(o["x"], o["y"], o["vx"], o["vy"])
        e = alvo - o["p"]
        v = o["v"]
        # distância de frenagem com desaceleração AMAX (+ atrito ajuda a frear)
        frenagem = v * abs(v) / (2 * AMAX)
        s = e - frenagem
        if abs(e) < 2 and abs(v) < 0.5:
            return -v                       # parado no alvo
        return AMAX if s > 0 else -AMAX
    bot.nome = "tempo mínimo (bang-bang ótimo) + predição"
    return bot
