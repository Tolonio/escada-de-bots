"""Bot de machine learning: rede neural pequena treinada por neuroevolução.

A rede NÃO conhece a física do pulo. Ela só recebe as medidas do sensor
(distância, tamanho e altura do obstáculo, velocidade, altura do dino...)
e escolhe uma ação. Uma população de redes joga ao mesmo tempo, no mesmo mundo;
as que vivem mais tempo viram "pais" da próxima geração (com mutações).

Uso:
    python ml.py            -> treina e salva rede_dino.json + treino_dino.csv
"""
import json
import os
import sys
import time

import numpy as np

from dino import Mundo, MAX_FRAMES, LARGURA, VMAX, jogar_episodio

N_ENT, N_OCULTA, N_SAI = 9, 8, 3
PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_REDE = os.path.join(PASTA, "rede_dino.json")


def entradas(o):
    return [o["dist"] / LARGURA, o["w"] / 75, o["h"] / 50, o["base"] / 65,
            o["dist2"] / LARGURA, o["v"] / VMAX, o["y"] / 105, o["vy"] / 13, 1.0]


def n_pesos():
    return N_ENT * N_OCULTA + N_OCULTA * N_SAI


def separar(p):
    a = N_ENT * N_OCULTA
    return p[:a].reshape(N_ENT, N_OCULTA), p[a:].reshape(N_OCULTA, N_SAI)


def rede_bot(pesos):
    W1, W2 = separar(np.asarray(pesos, dtype=float))
    def bot(o):
        h = np.tanh(np.asarray(entradas(o)) @ W1)
        return int(np.argmax(h @ W2))
    bot.nome = "rede neural (neuroevolução)"
    return bot


def carregar():
    with open(ARQ_REDE) as f:
        return rede_bot(json.load(f)["pesos"])


def avaliar_populacao(pop, seed, max_frames):
    """Todos os indivíduos jogam juntos no mesmo mundo (mesmos obstáculos)."""
    n = len(pop)
    W1 = np.stack([separar(p)[0] for p in pop])   # (n, ent, oc)
    W2 = np.stack([separar(p)[1] for p in pop])   # (n, oc, sai)
    m = Mundo(n, seed)
    while m.algum_vivo() and m.frame < max_frames:
        # o obstáculo é o mesmo para todos; só y/vy mudam por dino
        o = m.observar(0)
        base = np.array(entradas(o))
        X = np.tile(base, (n, 1))
        X[:, 6] = [d.y / 105 for d in m.dinos]
        X[:, 7] = [d.vy / 13 for d in m.dinos]
        h = np.tanh(np.einsum("ni,nio->no", X, W1))
        acoes = np.argmax(np.einsum("no,nos->ns", h, W2), axis=1)
        m.passo(acoes.tolist())
    return np.array([d.frames for d in m.dinos], dtype=float)


def treinar(pop_tam=150, elite=15, sigma=0.3, geracoes=60, seed=0, log=print):
    rng = np.random.default_rng(seed)
    pop = [rng.normal(0, 1, n_pesos()) for _ in range(pop_tam)]
    historico = []
    t0 = time.time()
    melhor = None
    for g in range(geracoes):
        # 2 mundos diferentes por geração -> a rede não decora uma pista
        fit = (avaliar_populacao(pop, 1000 + 2 * g, MAX_FRAMES) +
               avaliar_populacao(pop, 1001 + 2 * g, MAX_FRAMES)) / 2
        ordem = np.argsort(-fit)
        melhor = pop[ordem[0]]
        historico.append((g, float(fit[ordem[0]]), float(fit.mean()), time.time() - t0))
        log(f"geração {g:3d}  melhor={fit[ordem[0]]:7.0f}  média={fit.mean():7.0f}  "
            f"t={time.time() - t0:5.1f}s")
        if fit[ordem[0]] >= MAX_FRAMES:
            # confirma em mundos nunca vistos
            val = [jogar_episodio(rede_bot(melhor), 50000 + s) for s in range(10)]
            log(f"   validação em 10 mundos novos: {sum(v >= MAX_FRAMES for v in val)}/10 zerados")
            if min(val) >= MAX_FRAMES:
                break
        pais = [pop[i] for i in ordem[:elite]]
        pop = [p.copy() for p in pais]            # elitismo
        while len(pop) < pop_tam:
            pai = pais[rng.integers(elite)]
            mae = pais[rng.integers(elite)]
            mascara = rng.random(n_pesos()) < 0.5
            filho = np.where(mascara, pai, mae) + rng.normal(0, sigma, n_pesos())
            pop.append(filho)
    return melhor, historico


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    melhor, hist = treinar(seed=seed)
    with open(ARQ_REDE, "w") as f:
        json.dump({"pesos": melhor.tolist(), "entradas": N_ENT, "oculta": N_OCULTA}, f)
    with open(os.path.join(PASTA, "treino_dino.csv"), "w") as f:
        f.write("geracao,melhor_frames,media_frames,tempo_s\n")
        for linha in hist:
            f.write(",".join(str(x) for x in linha) + "\n")
    print(f"rede salva em {ARQ_REDE}")
