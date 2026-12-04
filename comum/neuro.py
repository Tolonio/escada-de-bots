"""Neuroevolução genérica: rede neural pequena (MLP) + algoritmo genético simples.

Usado pelos jogos 03 (flappy), 04 (pong) e 05 (pêndulo).
Não precisa de gradiente: cada geração, as redes que jogam melhor viram pais.
"""
import json
import time

import numpy as np


class MLP:
    def __init__(self, tamanhos, pesos=None):
        self.tam = list(tamanhos)
        self.n = sum((a + 1) * b for a, b in zip(self.tam[:-1], self.tam[1:]))
        self.p = np.zeros(self.n) if pesos is None else np.asarray(pesos, dtype=float)

    def __call__(self, x):
        h = np.asarray(x, dtype=float)
        i = 0
        camadas = list(zip(self.tam[:-1], self.tam[1:]))
        for k, (a, b) in enumerate(camadas):
            W = self.p[i:i + a * b].reshape(a, b); i += a * b
            bias = self.p[i:i + b]; i += b
            h = h @ W + bias
            if k < len(camadas) - 1:
                h = np.tanh(h)
        return h

    def salvar(self, arq, extra=None):
        with open(arq, "w") as f:
            json.dump({"tamanhos": self.tam, "pesos": self.p.tolist(), **(extra or {})}, f)

    @staticmethod
    def carregar(arq):
        with open(arq) as f:
            d = json.load(f)
        return MLP(d["tamanhos"], d["pesos"])


def evoluir(tamanhos, aptidao, pop=60, elite=8, sigma=0.3, geracoes=40, alvo=None,
            seed=0, log=print):
    """aptidao(mlp, geracao) -> número (maior = melhor). Para se atingir `alvo`."""
    rng = np.random.default_rng(seed)
    base = MLP(tamanhos)
    populacao = [rng.normal(0, 1, base.n) for _ in range(pop)]
    hist, t0, melhor = [], time.time(), None
    for g in range(geracoes):
        fit = np.array([aptidao(MLP(tamanhos, p), g) for p in populacao])
        ordem = np.argsort(-fit)
        melhor = populacao[ordem[0]]
        hist.append((g, float(fit[ordem[0]]), float(fit.mean()), time.time() - t0))
        log(f"geração {g:3d}  melhor={fit[ordem[0]]:9.1f}  média={fit.mean():9.1f}  t={time.time() - t0:5.1f}s")
        if alvo is not None and fit[ordem[0]] >= alvo:
            break
        pais = [populacao[i] for i in ordem[:elite]]
        populacao = [p.copy() for p in pais]
        while len(populacao) < pop:
            a, b = pais[rng.integers(elite)], pais[rng.integers(elite)]
            filho = np.where(rng.random(base.n) < 0.5, a, b) + rng.normal(0, sigma, base.n)
            populacao.append(filho)
    return MLP(tamanhos, melhor), hist


def salvar_hist(arq, hist):
    with open(arq, "w") as f:
        f.write("geracao,melhor,media,tempo_s\n")
        for h in hist:
            f.write(",".join(str(x) for x in h) + "\n")
