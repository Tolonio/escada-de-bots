"""Gera as imagens de comparação (teoria de controle × machine learning) para o post.

Para cada jogo, uma imagem 1080×1350 (retrato, bom para o LinkedIn) com:
  1. o MESMO instante do jogo, no mesmo mundo, jogado pelo melhor bot de controle
     (esquerda) e pela rede neural (direita);
  2. a curva de treino da rede, geração a geração, contra a linha do controlador,
     medido com a MESMA nota usada no treino (o controle não treina: já nasce ali);
  3. os resultados em mundos novos (comparar.py).

    python imagens/gerar_imagens.py
"""
import csv
import math
import textwrap
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.dirname(os.path.abspath(__file__))
C_CTRL, C_ML, C_TXT, C_MUTE, C_BG = "#2f6f62", "#7a4fa3", "#1f2328", "#6b7075", "#fbfaf7"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.edgecolor": "#cfcac0",
                     "axes.labelcolor": C_TXT, "xtick.color": C_MUTE, "ytick.color": C_MUTE})


def usar(pasta):
    """Importa os módulos de uma pasta de jogo (cada uma tem seu bots.py)."""
    for m in ("bots", "ml", "ql"):
        sys.modules.pop(m, None)
    p = os.path.join(RAIZ, pasta)
    sys.path[:] = [x for x in sys.path if not x.startswith(RAIZ + os.sep + "0")]
    sys.path.insert(0, p)
    sys.path.insert(1, os.path.join(RAIZ, "comum"))


def ler_csv(pasta, nome, sep=","):
    with open(os.path.join(RAIZ, pasta, nome), encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=sep))


def moldura(titulo, sub, nome_ctrl, nome_ml):
    fig = plt.figure(figsize=(10.8, 13.5), dpi=100, facecolor="white")
    fig.text(0.05, 0.965, titulo, fontsize=30, weight="bold", color=C_TXT, va="top")
    fig.text(0.05, 0.925, sub, fontsize=14, color=C_MUTE, va="top")
    a1 = fig.add_axes([0.05, 0.60, 0.43, 0.27])
    a2 = fig.add_axes([0.52, 0.60, 0.43, 0.27])
    for a, cor, rot, nome in ((a1, C_CTRL, "TEORIA DE CONTROLE", nome_ctrl), (a2, C_ML, "MACHINE LEARNING", nome_ml)):
        a.set_facecolor(C_BG)
        a.set_xticks([]); a.set_yticks([])
        for s in a.spines.values():
            s.set_color(cor); s.set_linewidth(3)
        a.set_title(f"{rot}\n{nome}", color=cor, fontsize=14, weight="bold", loc="left", pad=8)
    return fig, a1, a2


def curva(fig, x, y_ml, y_ctrl, xlabel, ylabel, nota, rotulo_ml="rede neural (melhor da geração)"):
    a = fig.add_axes([0.09, 0.27, 0.86, 0.25])
    a.plot(x, y_ml, color=C_ML, lw=3, label=rotulo_ml)
    a.axhline(y_ctrl, color=C_CTRL, lw=3, ls="--", label="controle (sem treino nenhum)")
    a.set_xlabel(xlabel); a.set_ylabel(ylabel)
    a.spines["top"].set_visible(False); a.spines["right"].set_visible(False)
    a.legend(loc="lower right", frameon=False, fontsize=12)
    a.set_title("Treino da rede × controlador", loc="left", fontsize=16, weight="bold", color=C_TXT, pad=10)
    fig.text(0.09, 0.205, textwrap.fill(nota, 105), fontsize=12, color=C_MUTE, va="top")
    return a


def rodape(fig, linhas):
    y = 0.155
    fig.text(0.05, y, "Em mundos que os bots nunca viram:", fontsize=15, weight="bold", color=C_TXT, va="top")
    for i, (cor, txt) in enumerate(linhas):
        fig.text(0.07, y - 0.035 - i * 0.03, "●", color=cor, fontsize=14, va="top")
        fig.text(0.095, y - 0.035 - i * 0.03, txt, color=C_TXT, fontsize=14, va="top")
    fig.text(0.95, 0.018, "github.com/Tolonio/escada-de-bots", ha="right", fontsize=12, color=C_MUTE)


def salvar(fig, nome):
    fig.savefig(os.path.join(SAIDA, nome), dpi=100, facecolor="white")
    plt.close(fig)
    print("ok", nome)


# =================================================================== DINO
def img_dino():
    usar("01-dino")
    import dino as D
    from bots import modelo_fisico
    from ml import carregar
    ctrl, rede = modelo_fisico(), carregar()
    m = D.Mundo(2, 424242)
    while m.frame < 9000:
        m.passo([ctrl(m.observar(0)), rede(m.observar(1))])
        o = m.observar(0)
        if m.frame > 5000 and o["base"] == 0 and o["w"] >= 50 and -o["w"] < o["dist"] < 0 \
                and m.dinos[0].y > 40 and m.dinos[1].y > 40:
            break
    fig, a1, a2 = moldura("Dinossauro", f"Mesmo mundo, mesmo instante (frame {m.frame}, jogo a {m.v:.1f} px/frame).",
                          "modelo físico do pulo", "rede 9→8→3 (neuroevolução)")
    for a, i, cor in ((a1, 0, C_CTRL), (a2, 1, C_ML)):
        a.set_xlim(0, 520); a.set_ylim(-15, 170)
        a.plot([0, 520], [0, 0], color="#888", lw=1.5)
        for ob in m.obstaculos:
            if ob.x < 520:
                a.add_patch(Rectangle((ob.x, ob.y), ob.w, ob.h, color="#2a9d8f" if ob.tipo.startswith("cacto") else "#6d597a"))
        x, y, w, h = m.dinos[i].caixa()
        a.add_patch(Rectangle((x, y), w, h, color=cor))
        a.text(510, 150, f"altura do pulo: {m.dinos[i].y:.0f} px", color=cor, fontsize=12, ha="right")
    t = ler_csv("01-dino", "treino_dino.csv")
    curva(fig, [int(r["geracao"]) for r in t], [float(r["melhor_frames"]) for r in t], D.MAX_FRAMES,
          "geração", "frames sobrevividos (máx. 12 000)",
          f"150 redes jogando juntas. A melhor chegou a 12 000 frames na geração "
          f"{next(int(r['geracao']) for r in t if float(r['melhor_frames']) >= 12000)} e passou na prova de 10 mundos novos na geração "
          f"{len(t) - 1} ({float(t[-1]['tempo_s']):.0f} s de treino). O controlador só usa a física: d = v·T/2 − (w + W)/2.")
    rodape(fig, [(C_CTRL, "modelo físico: zerou 50 de 50 mundos"), (C_ML, "rede neural: zerou 50 de 50 mundos"),
                 (C_MUTE, "limiar fixo (pula a 80 px, ignora a velocidade): 0 de 50")])
    salvar(fig, "01-dino.png")


# =================================================================== GALINHA
def desenha_rua(a, rua, cor):
    import galinha as G
    a.set_xlim(0, G.COLS); a.set_ylim(0, G.LINHAS)
    for r in range(G.LINHAS):
        f = rua.faixas.get(r)
        a.add_patch(Rectangle((0, r), G.COLS, 1, color="#555b61" if f else "#9cc58a"))
        if f:
            for x0, comp in f.carros:
                x = (x0 + f.v * rua.t) % G.VOLTA
                for o in (-G.VOLTA, 0):
                    a.add_patch(Rectangle((x + o + 0.06, r + 0.18), comp - 0.12, 0.64, color="#f4d35e"))
    a.add_patch(Circle((rua.c + 0.5, rua.r + 0.5), 0.36, color="white", ec=cor, lw=3))


def img_galinha():
    usar("02-galinha")
    import galinha as G
    from bots import planejador
    from ql import carregar
    ctrl, ql = planejador(30), carregar()
    r1, r2 = G.Rua(31337), G.Rua(31337)
    for _ in range(14):           # primeiros tiques: mesmo nível, posições diferentes
        r1.passo(ctrl(r1)); r2.passo(ql(r2))
    fig, a1, a2 = moldura("Galinha atravessando a rua", "Mesmo nível, mesmo tique (14). Os carros são os mesmos nos dois lados.",
                          "planejador preditivo (MPC)", "Q-learning (tabela 128×5)")
    desenha_rua(a1, r1, C_CTRL); desenha_rua(a2, r2, C_ML)
    t = ler_csv("02-galinha", "treino_galinha.csv")
    xs = [int(r["partida"]) for r in t]
    ys = [float(r["travessias"]) for r in t]
    media = [sum(ys[max(0, i - 19):i + 1]) / len(ys[max(0, i - 19):i + 1]) for i in range(len(ys))]
    curva(fig, xs, media, 155.0, "partida de treino", "travessias por partida (média de 20)", rotulo_ml="Q-learning (média das últimas 20 partidas)", nota=
          ("400 partidas de 2000 tiques. No começo ela explora ao acaso (morre ~250 vezes por partida). "
          "A tabela só enxerga 7 bits ao redor; o planejador prevê os carros e busca no espaço-tempo, "
          "executa 1 passo e replaneja (horizonte móvel)."))
    rodape(fig, [(C_CTRL, "planejador: 155 travessias, 0 mortes"), (C_ML, "Q-learning: 79 travessias, 5,6 mortes"),
                 (C_MUTE, "reativo (olha 1 tique): 95 travessias, 9,6 mortes")])
    salvar(fig, "02-galinha.png")


# =================================================================== FLAPPY
def img_flappy():
    usar("03-flappy")
    import flappy as F
    from bots import preditivo
    from ml import carregar
    ctrl, rede = preditivo(40), carregar()
    j1, j2 = F.Flappy(2024), F.Flappy(2024)
    while j1.pontos < 180:
        j1.passo(ctrl(j1.observar())); j2.passo(rede(j2.observar()))
    fig, a1, a2 = moldura("Flappy", f"Mesmo mundo, cano {j1.pontos}: o vão já fechou para {j1.proximo_cano().vao:.0f} px (começa com 120).",
                          "preditivo (busca 40 frames no futuro)", "rede 5→6→1 (neuroevolução)")
    for a, j, cor in ((a1, j1, C_CTRL), (a2, j2, C_ML)):
        a.set_xlim(0, 600); a.set_ylim(0, F.ALTURA)
        for c in j.canos:
            a.add_patch(Rectangle((c.x, c.centro + c.vao / 2), F.CANO_W, F.ALTURA, color="#5aa469"))
            a.add_patch(Rectangle((c.x, 0), F.CANO_W, c.centro - c.vao / 2, color="#5aa469"))
        a.add_patch(Circle((F.X_PASSARO, j.y), F.RAIO, color=cor if j.vivo else "#999"))
        if not j.vivo:
            a.text(300, 200, "bateu", ha="center", fontsize=20, color=cor, weight="bold")
    t = ler_csv("03-flappy", "treino_flappy.csv")
    # mesma nota do treino: média de frames em 2 mundos, até 300 canos
    import ml as MLmod
    b = ctrl
    tot = 0
    for g in range(3):
        for s in (2 * g, 2 * g + 1):
            jj = F.Flappy(5000 + s)
            while jj.vivo and jj.pontos < MLmod.CANOS_TREINO:
                jj.passo(b(jj.observar()))
            tot += jj.frame
    nota_ctrl = tot / 6
    curva(fig, [int(r["geracao"]) for r in t], [float(r["melhor"]) for r in t], nota_ctrl,
          "geração", "frames vivo (máx. = 300 canos)",
          f"50 redes por geração, 40 gerações, {float(t[-1]['tempo_s']):.0f} s de treino. Detalhe: o PD clássico "
          "ficou PIOR que o liga-desliga aqui, porque bater a asa é um pulso e o termo D sobe a oscilação.")
    rodape(fig, [(C_CTRL, "preditivo: 300 de 300 canos em 20 de 20 mundos"), (C_ML, "rede neural: 271 canos em média, zerou 10 de 20"),
                 (C_MUTE, "liga-desliga: 215 · PD Kd=0,5: 180 · PD Kd=2: 42")])
    salvar(fig, "03-flappy.png")


# =================================================================== PONG
def img_pong():
    usar("04-pong")
    import pong as P
    from bots import pd_preditivo
    from ml import carregar
    ctrl, rede = pd_preditivo(0.1, 0.8), carregar()
    j1, j2 = P.Pong(77), P.Pong(77)
    while True:
        j1.passo(ctrl(j1.observar())); j2.passo(rede(j2.observar()))
        if j1.rebatidas >= 25 and j1.vx > 0 and j1.x > 470:
            break
    fig, a1, a2 = moldura("Pong (raquete com massa)", f"Rebatida {j1.rebatidas + 1}: bola a {j1.vel:.1f} px/frame. A raquete só controla a aceleração (|u| ≤ 1).",
                          "PD + predição do ponto de chegada", "rede 7→10→1 (neuroevolução)")
    for a, j, cor in ((a1, j1, C_CTRL), (a2, j2, C_ML)):
        a.set_xlim(0, P.LARG); a.set_ylim(P.ALT, 0)
        a.add_patch(Rectangle((P.X_RAQUETE, j.p - P.RAQ_H / 2), 10, P.RAQ_H, color=cor))
        if j.vivo:
            a.add_patch(Circle((j.x, j.y), P.BOLA_R + 2, color=C_TXT))
            alvo = P.prever_y(j.x, j.y, j.vx, j.vy)
            a.plot([j.x, P.X_RAQUETE], [j.y, alvo], ls=":", color="#e07a5f", lw=2)
        a.text(15, 30, f"rebatidas: {j.rebatidas}" + ("" if j.vivo else " (perdeu)"), color=cor, fontsize=13)
    t = ler_csv("04-pong", "treino_pong.csv")
    import ml as MLmod
    tot = 0
    for g in range(3):
        for s in (3 * g, 3 * g + 1, 3 * g + 2):
            jj = P.Pong(7000 + s)
            while jj.vivo and jj.rebatidas < MLmod.REB_TREINO:
                jj.passo(ctrl(jj.observar()))
            tot += jj.rebatidas
    curva(fig, [int(r["geracao"]) for r in t], [float(r["melhor"]) for r in t], tot / 9,
          "geração", "rebatidas (treino vai até 60)",
          f"60 redes por geração, {float(t[-1]['tempo_s']):.0f} s de treino. A rede bateu 60 no treino, mas em "
          "mundos novos fez só 54 em média. Lição do controle: P, PD e PID seguindo a bola chegam atrasados; "
          "o problema era a referência, não o ganho.")
    rodape(fig, [(C_CTRL, "PD + predição: 200 de 200 rebatidas em 20 de 20 partidas"), (C_ML, "rede neural: 54 rebatidas em média"),
                 (C_MUTE, "P seguidor: 41 · PD seguidor: 22 · PID seguidor: 21")])
    salvar(fig, "04-pong.png")


# =================================================================== PÊNDULO
def img_pendulo():
    usar("05-pendulo")
    import pendulo as PE
    from bots import lqr
    from ml import carregar
    ctrl, rede = lqr((1, 1, 100, 10), 0.01), carregar()
    PE.PETELECO = 1.2
    p1, p2 = PE.Pendulo(555), PE.Pendulo(555)
    h1, h2 = [], []
    alvo = None
    while p1.passos < 1500:
        p1.passo(ctrl(p1.observar())); p2.passo(rede(p2.observar()))
        h1.append(math.degrees(p1.s[2])); h2.append(math.degrees(p2.s[2]))
        if alvo is None and p1.passos > 900 and abs(h1[-1] - h1[-2]) > 1.0:
            alvo = p1.passos + 12
        if alvo and p1.passos >= alvo:
            break
    fig, a1, a2 = moldura("Pêndulo invertido", f"Mesmo peteleco, no mesmo instante (t = {p1.passos * PE.DT:.1f} s).",
                          "LQR, Q = diag(1, 1, 100, 10)", "rede 4→6→1 (neuroevolução)")
    for a, p, h, cor in ((a1, p1, h1, C_CTRL), (a2, p2, h2, C_ML)):
        x, _, t, _ = p.s
        a.set_xlim(-2.6, 2.6); a.set_ylim(-1.2, 1.35); a.set_aspect("auto")
        a.plot([-2.4, 2.4], [-0.15, -0.15], color="#888", lw=2)
        a.add_patch(Rectangle((-2.45, -0.3), 0.05, 0.3, color="#e63946")); a.add_patch(Rectangle((2.4, -0.3), 0.05, 0.3, color="#e63946"))
        a.add_patch(Rectangle((x - 0.3, -0.12), 0.6, 0.2, color="#3d5a99"))
        a.plot([x, x + math.sin(t) * 1.0], [0.08, 0.08 + math.cos(t) * 1.0], color=cor, lw=7, solid_capstyle="round")
        n = len(h[-250:])
        a.plot([-2.5 + 5.0 * i / 250 for i in range(n)], [-0.75 + v / 12 * 0.35 for v in h[-250:]], color=cor, lw=1.8)
        a.text(-2.5, -1.12, f"θ (últimos 5 s)   x = {x:+.2f} m   θ = {math.degrees(t):+.1f}°", fontsize=11, color=C_MUTE)
    t = ler_csv("05-pendulo", "treino_pendulo.csv")
    curva(fig, [int(r["geracao"]) for r in t], [float(r["melhor"]) for r in t], 60.0 - 0.5 * 0.3,
          "geração", "segundos em pé (máx. 60)",
          f"A rede aprendeu a equilibrar em só {len(t)} gerações (< 1 s de treino). O LQR é calculado, não treinado: "
          "ganhos ótimos da equação de Riccati no modelo linearizado. A diferença aparece na robustez.")
    rodape(fig, [(C_CTRL, "LQR: 20 de 20 com petelecos de até 1,8 rad/s"), (C_ML, "rede neural: 20 de 20 até 1,2 rad/s; 0 de 20 a 1,8"),
                 (C_MUTE, "PD só no ângulo: o carrinho sai do trilho (0 de 20)")])
    PE.PETELECO = 0.6
    salvar(fig, "05-pendulo.png")


# =================================================================== 2048
def img_2048():
    usar("06-2048")
    import jogo2048 as J
    from bots import expectimax, monte_carlo
    import random
    b1, b2 = expectimax(2), monte_carlo(20, 30)
    j1, j2 = J.Jogo(9), J.Jogo(9)
    for _ in range(700):
        for j, b in ((j1, b1), (j2, b2)):
            if not j.acabou():
                d = b(j.tab, j.rng)
                if not j.passo(d):
                    j.passo(J.movimentos_validos(j.tab)[0])
    cores = {0: "#cdc1b4", 1: "#eee4da", 2: "#ede0c8", 3: "#f2b179", 4: "#f59563", 5: "#f67c5f", 6: "#f65e3b",
             7: "#edcf72", 8: "#edcc61", 9: "#edc850", 10: "#edc53f", 11: "#edc22e"}
    fig, a1, a2 = moldura("2048", "Aqui não tem controle nem rede: é estratégia sob incerteza. Mesmo jogo, jogada 700.",
                          "expectimax (árvore máx./média)", "Monte Carlo (20 simulações)")
    a1.set_title("BUSCA COM MODELO\nexpectimax (máximo / média)", color=C_CTRL, fontsize=14, weight="bold", loc="left", pad=8)
    a2.set_title("BUSCA POR SIMULAÇÃO\nMonte Carlo (20 × 30 jogadas)", color=C_ML, fontsize=14, weight="bold", loc="left", pad=8)
    for a, j in ((a1, j1), (a2, j2)):
        a.set_xlim(0, 4); a.set_ylim(0, 4); a.set_facecolor("#bbada0")
        for i, v in enumerate(j.tab):
            r, c = divmod(i, 4)
            a.add_patch(FancyBboxPatch((c + 0.06, 3 - r + 0.06), 0.88, 0.88, boxstyle="round,pad=0,rounding_size=0.06",
                                       color=cores.get(v, "#3c3a32")))
            if v:
                a.text(c + 0.5, 3 - r + 0.5, str(1 << v), ha="center", va="center", weight="bold",
                       fontsize=20 if v < 10 else 16, color="#776e65" if v <= 2 else "white")
        a.text(0.05, -0.25, f"pontos {j.pontos}" + ("   (fim de jogo)" if j.acabou() else ""), fontsize=12, color=C_MUTE)
    res = ler_csv("06-2048", "resultados_2048.csv", ";")
    a = fig.add_axes([0.30, 0.27, 0.65, 0.25])
    nomes = [r["bot"].split(" (")[0] + (" p2" if "profundidade 2" in r["bot"] else " p1" if "profundidade 1" in r["bot"] else "") for r in res]
    vals = [float(r["pontos_medios"]) for r in res]
    cores_b = [C_CTRL if "expectimax" in n else C_ML if "Monte" in n else "#b8b2a7" for n in nomes]
    a.barh(nomes[::-1], vals[::-1], color=cores_b[::-1])
    for i, v in enumerate(vals[::-1]):
        a.text(v + 500, i, f"{v:,.0f}".replace(",", "."), va="center", fontsize=12, color=C_TXT)
    a.spines["top"].set_visible(False); a.spines["right"].set_visible(False)
    a.set_xlabel("pontos médios"); a.set_xlim(0, max(vals) * 1.18)
    a.set_title("Pontos médios por bot", loc="left", fontsize=16, weight="bold", color=C_TXT, pad=10)
    fig.text(0.09, 0.205, "Próximo passo: um 2048 com machine learning de verdade (rede n-tupla com TD-learning).",
             fontsize=12, color=C_MUTE, va="top")
    rodape(fig, [(C_CTRL, "expectimax prof. 2: 41 013 pontos, chegou a 4096"), (C_ML, "Monte Carlo: 12 825 pontos, chegou a 1024"),
                 (C_MUTE, "regra do canto: 2 334 · aleatório: 1 101")])
    salvar(fig, "06-2048.png")


# =================================================================== RESUMO
def img_resumo():
    fig = plt.figure(figsize=(10.8, 13.5), dpi=100, facecolor="white")
    fig.text(0.05, 0.965, "Teoria de controle × machine learning", fontsize=30, weight="bold", color=C_TXT, va="top")
    fig.text(0.05, 0.925, "Mesmos mundos, que nenhum bot viu antes. 100% = resultado do melhor controlador.\n(O 2048 ficou de fora: lá os bots são de busca, sem rede neural.)",
             fontsize=14, color=C_MUTE, va="top")
    jogos = ["Dinossauro\n(50 mundos)", "Galinha\n(travessias)", "Flappy\n(300 canos)", "Pong\n(200 rebatidas)", "Pêndulo\n(peteleco 1,8)"]
    ctrl = [100, 100, 100, 100, 100]
    ml = [100, 79.4 / 155 * 100, 270.8 / 300 * 100, 54.2 / 200 * 100, 15.9 / 60 * 100]
    nomes_c = ["modelo físico", "planejador MPC", "busca no futuro", "PD + predição", "LQR"]
    nomes_m = ["rede neural", "Q-learning", "rede neural", "rede neural", "rede neural"]
    a = fig.add_axes([0.24, 0.2, 0.7, 0.66])
    import numpy as np
    y = np.arange(len(jogos))[::-1] * 1.0
    a.barh(y + 0.2, ctrl, 0.38, color=C_CTRL, label="teoria de controle / modelo")
    a.barh(y - 0.2, ml, 0.38, color=C_ML, label="machine learning")
    for yi, c, m, nc, nm in zip(y, ctrl, ml, nomes_c, nomes_m):
        a.text(c - 2, yi + 0.2, f"{nc}  {c:.0f}%", ha="right", va="center", color="white", fontsize=12, weight="bold")
        a.text(max(m, 30) - 2 if m > 30 else m + 2, yi - 0.2, f"{nm}  {m:.0f}%", ha="right" if m > 30 else "left", va="center",
               color="white" if m > 30 else C_ML, fontsize=12, weight="bold")
    a.set_yticks(y); a.set_yticklabels(jogos, fontsize=14, color=C_TXT)
    a.set_xlim(0, 100); a.set_xlabel("% do máximo")
    a.spines["top"].set_visible(False); a.spines["right"].set_visible(False)
    a.legend(loc="lower center", bbox_to_anchor=(0.4, -0.14), ncol=2, frameon=False, fontsize=13)
    fig.text(0.05, 0.085, "Quando existe um bom modelo do jogo, o controle clássico zera sem nenhum treino.\n"
             "A rede aprende sozinha, sem saber a física: empata no dinossauro, chega perto no Flappy\n"
             "e fica para trás onde é preciso prever (Pong) ou aguentar perturbações (pêndulo).",
             fontsize=14, color=C_TXT, va="top")
    fig.text(0.95, 0.018, "github.com/Tolonio/escada-de-bots", ha="right", fontsize=12, color=C_MUTE)
    salvar(fig, "00-resumo.png")


if __name__ == "__main__":
    img_resumo(); img_dino(); img_galinha(); img_flappy(); img_pong(); img_pendulo(); img_2048()
