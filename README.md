# Escada de bots 🎮🤖

Seis jogos simples, cada um com **vários bots**: controle clássico (liga-desliga, P, PD, PID, cascata, LQR, tempo mínimo), controle preditivo e busca (MPC, BFS, expectimax, Monte Carlo) e **machine learning** (neuroevolução e Q-learning).

A ideia é subir degrau por degrau: primeiro jogos em que dá para medir tudo e testar uma teoria de controle simples, depois os mais difíceis, até chegar no objetivo final, o bot da Crescencia no Blasphemous 2.

**▶ Ver os bots jogando no navegador:** abra `docs/index.html`, ou dê dois cliques em `abrir_no_navegador.bat`. Também está no GitHub Pages, se estiver ativado.

| # | Jogo | O que exercita | Bots |
|---|---|---|---|
| 1 | Dinossauro | temporização, modelo físico | limiar fixo, tempo até colisão, modelo físico, rede neural |
| 2 | Galinha atravessando a rua | planejamento com previsão | só sobe, reativo, planejador (MPC/BFS), Q-learning |
| 3 | Flappy | atuador binário (pulso) | liga-desliga, PD, preditivo (busca no futuro), rede neural |
| 4 | Pong (squash) | planta com massa (duplo integrador) | P, PD, PID, PD + predição, tempo mínimo, rede neural |
| 5 | Pêndulo invertido | o robô equilibrista em 1D | liga-desliga, PD no ângulo, PD em cascata, 2 LQR, rede neural |
| 6 | 2048 | estratégia sob incerteza | aleatório, regra do canto, guloso, Monte Carlo, expectimax |

## Como rodar (Windows)

1. Dê dois cliques em `0_instalar.bat` (instala o `numpy`; o Python já está no PC).
2. Use os outros `.bat`:
   - `abrir_no_navegador.bat`: todos os jogos com os bots, no Chrome
   - `dino_ver_bots.bat`: o dinossauro numa janela do Python (tkinter), com os 4 bots correndo juntos
   - `treinar_ml.bat`: treina de novo todas as redes neurais e o Q-learning
   - `comparar_todos.bat`: roda os bots em mundos novos e gera os `resultados_*.csv` (separados por `;`, abrem direto no Excel)
   - `montar_pagina.bat`: atualiza `docs/index.html` com os pesos e resultados novos

No Linux/terminal: `pip install numpy`, depois `python 01-dino/comparar.py` etc.

## Resultados (mundos que os bots nunca viram)

### 1. Dinossauro: 50 mundos, zerar = sobreviver 12 000 frames
| bot | frames (média) | zerou |
|---|---|---|
| limiar fixo (D=80) | 3 055 | 0/50 |
| tempo até colisão (τ=12) | 11 873 | 48/50 |
| **modelo físico** | 12 000 | **50/50** |
| **rede neural** | 12 000 | **50/50** |

O limiar fixo ignora a velocidade e começa a pular cedo demais quando o jogo acelera. O modelo físico não precisa de nenhum ajuste: `d_pulo = v·T/2 − (w + W)/2`.

### 2. Galinha: 20 partidas de 2000 tiques
| bot | travessias | mortes |
|---|---|---|
| só sobe | 10,4 | 982,9 |
| reativo (1 tique) | 95,2 | 9,6 |
| **planejador (horizonte 30)** | **155,0** | **0** |
| Q-learning | 79,4 | 5,6 |

O planejador é um MPC de verdade: prevê os carros, busca o caminho no espaço-tempo, executa só o primeiro passo e replaneja. O Q-learning chega perto do reativo, que é o máximo que dá para fazer enxergando só 7 bits.

### 3. Flappy: 20 mundos, o vão fecha de 120 para 76 px
| bot | canos (média) | zerou (300) |
|---|---|---|
| liga-desliga | 214,7 | 0/20 |
| PD (Kd=0,5) | 180,1 | 0/20 |
| PD (Kd=1) | 133,2 | 0/20 |
| PD (Kd=2) | 42,3 | 0/20 |
| **preditivo (busca 40 frames)** | **300** | **20/20** |
| rede neural | 270,8 | 10/20 |

Resultado contraintuitivo e interessante: **com atuador de pulso, o PD fica pior que o liga-desliga.** O termo D desloca o instante de disparo e a oscilação sobe, até bater no cano de cima.

### 4. Pong: 20 partidas, a raquete tem massa (|aceleração| ≤ 1)
| bot | rebatidas (média) | zerou (200) |
|---|---|---|
| P seguidor | 40,6 | 0/20 |
| PD seguidor | 21,6 | 0/20 |
| PID seguidor | 21,1 | 0/20 |
| **PD + predição** | **200** | **20/20** |
| **tempo mínimo + predição** | **200** | **20/20** |
| rede neural | 54,2 | 0/20 |

Lição: o problema é de **referência**, não de ganho. Seguir a posição atual da bola sempre chega atrasado, e o integral não resolve um erro de atraso. Com feedforward (prever onde a bola vai chegar), até o PD simples zera.

### 5. Pêndulo invertido: 20 partidas de 60 s, com petelecos aleatórios
| bot | peteleco 0,6 | peteleco 1,2 | peteleco 1,8 | \|x\| máx (1,2) |
|---|---|---|---|---|
| liga-desliga | 0/20 | 0/20 | 0/20 | 2,41 m (saiu) |
| PD só no ângulo | 0/20 | 0/20 | 0/20 | 2,41 m (saiu) |
| PD ângulo + PD posição | 20/20 | 20/20 | 14/20 | 1,39 m |
| LQR, Q = diag(1, 1, 10, 1) | 20/20 | 20/20 | 0/20 | **0,58 m** |
| **LQR, Q = diag(1, 1, 100, 10)** | 20/20 | 20/20 | **20/20** | 0,78 m |
| rede neural | 20/20 | 20/20 | 0/20 | 1,83 m |

Penalizar mais o ângulo e a velocidade angular no LQR deixou o controle muito mais robusto. Na posição, o PD em cascata tem sinal "ao contrário" (fase não mínima): para voltar à esquerda, o carrinho primeiro vai para a direita.

### 6. 2048
| bot | pontos (média) | maior peça | partidas |
|---|---|---|---|
| aleatório | 1 101 | 256 | 30 |
| regra do canto | 2 334 | 512 | 30 |
| guloso | 2 748 | 512 | 30 |
| Monte Carlo (20×30) | 12 825 | 1024 | 3 |
| expectimax prof. 1 | 9 808 | 1024 | 10 |
| **expectimax prof. 2** | **41 013** | **4096** | 3 |

Os bots de busca são lentos em Python e jogaram poucas partidas. Na versão do navegador (JavaScript), o expectimax chegou a 2048 em 5 de 5 partidas de teste.

## Estrutura

```
01-dino/      dino.py (jogo) · bots.py · ml.py (neuroevolução) · comparar.py · ver.py (janela tkinter)
02-galinha/   galinha.py · bots.py · ql.py (Q-learning) · comparar.py
03-flappy/    flappy.py · bots.py · ml.py · comparar.py
04-pong/      pong.py · bots.py · ml.py · comparar.py
05-pendulo/   pendulo.py · bots.py (inclui LQR) · ml.py · comparar.py
06-2048/      jogo2048.py · bots.py · comparar.py
comum/        neuro.py: rede neural + algoritmo genético usados pelos jogos 3, 4 e 5
docs/         página com todos os jogos (modelo.html + montar.py → index.html)
IDEIAS.md     próximos jogos e experimentos
```

Os arquivos `treino_*.csv` guardam a curva de aprendizado de cada ML (geração, melhor, média, tempo) e podem ir para um artigo.
