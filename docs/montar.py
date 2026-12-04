"""Monta docs/index.html a partir de docs/modelo.html + pesos treinados + resultados.

    python docs/montar.py
Rode depois de treinar (ml.py / ql.py) e comparar (comparar.py) em cada pasta.
"""
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "05-pendulo"))
from bots import ganhos_lqr  # noqa: E402


def ler(*p):
    caminho = os.path.join(RAIZ, *p)
    if not os.path.exists(caminho):
        return None
    with open(caminho, encoding="utf-8") as f:
        return f.read()


def json_de(*p):
    t = ler(*p)
    return json.loads(t) if t else None


dados = {
    "dino": (json_de("01-dino", "rede_dino.json") or {}).get("pesos"),
    "galinha": json_de("02-galinha", "q_galinha.json"),
    "flappy": json_de("03-flappy", "rede_flappy.json"),
    "pong": json_de("04-pong", "rede_pong.json"),
    "pendulo": json_de("05-pendulo", "rede_pendulo.json"),
    "lqr1": ganhos_lqr().tolist(),
    "lqr2": ganhos_lqr((1, 1, 100, 10), 0.01).tolist(),
    "csv": {
        "dino": ler("01-dino", "resultados_dino.csv"),
        "galinha": ler("02-galinha", "resultados_galinha.csv"),
        "flappy": ler("03-flappy", "resultados_flappy.csv"),
        "pong": ler("04-pong", "resultados_pong.csv"),
        "pendulo": ler("05-pendulo", "resultados_pendulo.csv"),
        "2048": ler("06-2048", "resultados_2048.csv"),
    },
}
modelo = ler("docs", "modelo.html")
saida = modelo.replace("/*DADOS*/null", json.dumps(dados, separators=(",", ":")))
with open(os.path.join(RAIZ, "docs", "index.html"), "w", encoding="utf-8") as f:
    f.write(saida)
print("docs/index.html gerado:", len(saida) // 1024, "KB")
