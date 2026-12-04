"""Mostra os bots jogando ao mesmo tempo, no mesmo mundo (tkinter, já vem com o Python).

    python ver.py            -> todos os bots
Teclas: ESPAÇO pausa, +/- muda a velocidade, R reinicia com outro mundo.
"""
import os
import random
import tkinter as tk

import dino as D
from bots import limiar_fixo, tempo_ate_colisao, modelo_fisico

ALT = 260
CHAO = 220


def montar_bots():
    bots = [limiar_fixo(80), tempo_ate_colisao(12), modelo_fisico()]
    cores = ["#e07a5f", "#f2cc8f", "#81b29a", "#3d405b"]
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rede_dino.json")):
        from ml import carregar
        bots.append(carregar())
    return bots, cores[:len(bots)]


class Visual:
    def __init__(self):
        self.raiz = tk.Tk()
        self.raiz.title("Dinossauro — bots lado a lado")
        self.c = tk.Canvas(self.raiz, width=D.LARGURA, height=ALT + 110, bg="#f7f7f7")
        self.c.pack()
        self.bots, self.cores = montar_bots()
        self.vel = 1
        self.pausa = False
        self.raiz.bind("<space>", lambda e: setattr(self, "pausa", not self.pausa))
        self.raiz.bind("+", lambda e: setattr(self, "vel", min(16, self.vel * 2)))
        self.raiz.bind("=", lambda e: setattr(self, "vel", min(16, self.vel * 2)))
        self.raiz.bind("-", lambda e: setattr(self, "vel", max(1, self.vel // 2)))
        self.raiz.bind("r", lambda e: self.reiniciar())
        self.reiniciar()
        self.laco()
        self.raiz.mainloop()

    def reiniciar(self):
        self.m = D.Mundo(len(self.bots), random.randrange(10**6))

    def laco(self):
        if not self.pausa:
            for _ in range(self.vel):
                if self.m.algum_vivo() and self.m.frame < D.MAX_FRAMES:
                    acoes = [b(self.m.observar(i)) for i, b in enumerate(self.bots)]
                    self.m.passo(acoes)
        self.desenhar()
        self.raiz.after(16, self.laco)

    def desenhar(self):
        c = self.c
        c.delete("all")
        c.create_line(0, CHAO, D.LARGURA, CHAO, fill="#555")
        for o in self.m.obstaculos:
            cor = "#2a9d8f" if o.tipo.startswith("cacto") else "#6d597a"
            c.create_rectangle(o.x, CHAO - o.y - o.h, o.x + o.w, CHAO - o.y, fill=cor, outline="")
        for i, d in enumerate(self.m.dinos):
            x, y, w, h = d.caixa()
            x += i * 12  # pequeno deslocamento para ver todos
            cor = self.cores[i] if d.vivo else "#cccccc"
            c.create_rectangle(x, CHAO - y - h, x + w, CHAO - y, fill=cor, outline="#333",
                               stipple="" if d.vivo else "gray50")
        c.create_text(10, 10, anchor="nw", font=("Consolas", 11),
                      text=f"frame {self.m.frame}/{D.MAX_FRAMES}   velocidade do jogo {self.m.v:.1f} px/frame   "
                           f"x{self.vel} (+/-)   espaço=pausa  R=novo mundo")
        for i, (b, d) in enumerate(zip(self.bots, self.m.dinos)):
            y0 = ALT + 10 + i * 24
            c.create_rectangle(10, y0, 26, y0 + 16, fill=self.cores[i], outline="")
            estado = "vivo" if d.vivo else "bateu"
            c.create_text(34, y0, anchor="nw", font=("Consolas", 11),
                          text=f"{b.nome:32s} {d.frames // 6:6d} pontos  ({estado})")


if __name__ == "__main__":
    Visual()
