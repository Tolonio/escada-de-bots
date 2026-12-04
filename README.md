# Escada de bots: teoria de controle × machine learning em 6 jogos

![Resumo: controle × machine learning](imagens/00-resumo.png)

## Como começou: o bot que não deu certo

O objetivo original era um bot que vencesse a **Crescencia**, chefe da DLC *The Third Sin* do **Blasphemous 2**, um jogo comercial de ação 2D para Windows.

A primeira tentativa foi direto no jogo:

```
Blasphemous 2  <──  plugin BlasBot.dll (C#, MelonLoader)  ──TCP 127.0.0.1:7777──>  Python
                    • lê a posição do personagem, da chefe e das hitboxes    • grava as lutas
                    • injeta botões no InputManager                          • cataloga os ataques
                    • muda a velocidade do jogo (timeScale)                  • decide as ações
```

- **C# / .NET 8 + MelonLoader + Blasphemous ModdingAPI:** um mod que roda dentro do jogo, lê o estado e aperta os botões.
- **Python:** grava as lutas, monta um catálogo de ataques (`attacks.json`) e um bot de regras que reage a cada animação da chefe.

O plugin chegou a compilar, mas **não consegui fechar o ciclo**: o bot nunca chegou a lutar de verdade, e o catálogo de ataques nunca foi gerado. Olhando para trás, a dificuldade não estava num detalhe. Estava em atacar tudo de uma vez:

- **Não existe API.** Cada número (posição, vida, animação da chefe) precisa ser descoberto por engenharia reversa dentro do jogo.
- **Ler e agir ao mesmo tempo:** injetar comandos sem quebrar o controle normal do jogo.
- **Tempo real:** cada luta dura minutos de verdade. Não dá para treinar milhares de vezes por hora, que é do que um machine learning precisa.
- **Sem modelo:** não sei as equações da chefe, então não dá para projetar um controlador "no papel".
- **Ambiente:** o jogo roda só no Windows, e a ideia era treinar no notebook com Ubuntu.

Quando tudo falha ao mesmo tempo, não dá para saber **qual** parte falhou.

## A mudança de plano: subir degrau por degrau

Resolvi tentar algo mais simples: fazer **meus próprios jogos**, pequenos e com física conhecida. Assim eu controlo a simulação, rodo milhares de partidas por minuto e meço tudo. Em cada jogo coloquei para competir, **nos mesmos mundos**:

- **teoria de controle** (liga-desliga, P, PD, PID, cascata, LQR, tempo mínimo);
- **controle preditivo e busca** (MPC, busca no espaço-tempo, expectimax, Monte Carlo);
- **machine learning** (neuroevolução e Q-learning), aprendendo sozinho, sem saber a física.

Cada jogo ensina uma coisa que o bot do Blasphemous vai precisar: temporização, prever o futuro, atuador limitado, perturbações, decisão sob incerteza.

**▶ Ver os bots jogando no navegador:** abra [`docs/index.html`](docs/index.html), ou dê dois cliques em `abrir_no_navegador.bat`.

---

## Bibliotecas e ferramentas

| O quê | Para quê |
|---|---|
| **Python 3** (biblioteca padrão: `random`, `math`, `collections.deque`, `json`, `csv`, `tkinter`) | física dos jogos, bots, busca em largura, janela do dinossauro |
| **NumPy** | as redes neurais e o algoritmo genético (feitos à mão, **sem PyTorch nem TensorFlow**), e o LQR (equação de Riccati) |
| **Matplotlib** | as imagens de comparação desta página |
| **HTML + Canvas + JavaScript puro** | a página que roda os 6 jogos no navegador, com os pesos treinados no Python |
| **Playwright** | testar a página automaticamente e tirar prints |

Tudo é **determinístico com semente**: o mesmo `seed` gera o mesmo mundo para todos os bots, e as comparações usam mundos que nenhum bot viu no treino.

---

## Passo a passo, jogo por jogo

### 1. Dinossauro (o do Chrome)
![Dinossauro](imagens/01-dino.png)

**Implementação.** Física em pixels e frames: gravidade 0,8 px/frame², pulo com 13 px/frame (32,5 frames no ar), velocidade do jogo subindo de 6 para 15 px/frame. Há cactos em grupos e pássaros em 3 alturas, e o dinossauro pode pular ou abaixar (no ar, abaixar vira queda rápida). Vários dinossauros correm **no mesmo mundo**, o que permite comparar e treinar uma população inteira de uma vez.

**Bots.**
1. **Limiar fixo:** pula quando o obstáculo está a 80 px.
2. **Tempo até colisão:** pula quando `distância / velocidade < τ`.
3. **Modelo físico:** pula quando `d ≤ v·T/2 − (w + W)/2`, para o topo do pulo cair no meio do obstáculo. Nenhum parâmetro ajustado.
4. **Rede neural 9→8→3** treinada por **neuroevolução**: 150 redes jogam juntas, as 15 melhores viram pais (cruzamento + mutação gaussiana), e duas pistas diferentes por geração evitam que decorem o caminho.

**Desafios.** A primeira versão ficou fácil demais: todo mundo zerava. Aumentei a velocidade máxima e encurtei a distância entre obstáculos. O limiar fixo, que parecia razoável, **falha porque ignora a velocidade**.

### 2. Galinha atravessando a rua
![Galinha](imagens/02-galinha.png)

**Implementação.** Grade 11×10, faixas de carros com velocidade e sentido fixos. Cada travessia deixa o nível 8% mais rápido. O movimento dos carros é determinístico, então dá para **prever** onde eles estarão.

**Bots.**
1. **Só sobe:** a linha de base.
2. **Reativo:** olha 1 tique à frente; é um liga-desliga baseado só no presente.
3. **Planejador (MPC):** busca em largura no espaço-tempo `(linha, coluna, tique)` até a chegada, com horizonte de 30 tiques. Executa só o primeiro passo e **replaneja** a cada tique (horizonte móvel).
4. **Q-learning tabular:** 128 estados (7 bits de perigo ao redor) × 5 ações; recompensa +1 ao subir, +10 ao atravessar, −20 ao morrer.

**Desafios.** A velocidade crescia sem limite e os carros passavam a "pular" a galinha entre um tique e outro; limitei o crescimento a 2,2×. Treinar o Q-learning por mais tempo **não** melhorou: com só 7 bits de visão, ele já está no teto do que consegue enxergar.

### 3. Flappy
![Flappy](imagens/03-flappy.png)

**Implementação.** O único atuador é **binário**: bater a asa, um pulso (como um PWM). O vão entre os canos começa com 120 px e fecha 0,2 px a cada cano, até 76 px.

**Bots.**
1. **Liga-desliga:** bate a asa quando está abaixo da referência.
2. **PD:** `u = Kp·erro − Kd·vy`, e bate a asa quando `u > 0`.
3. **Preditivo:** usa o modelo para simular 40 frames à frente, com busca em profundidade e poda de estados repetidos. Só deixa de bater a asa se ainda existir um futuro sem colisão.
4. **Rede neural 5→6→1** por neuroevolução.

**Desafios.**
- **Bug de referência:** o bot mirava o próximo cano cedo demais e batia na quina do atual.
- Algumas sequências de canos ficaram fisicamente **impossíveis**; reajustei a geração dos mundos.
- A busca no futuro explodia em tempo; resolvi discretizando o estado e podando os repetidos.
- **Resultado contraintuitivo:** o **PD ficou pior que o liga-desliga**. Com atuador de pulso, o termo D antecipa o disparo e a oscilação sobe, até bater no cano de cima. Quanto maior o Kd, pior.

### 4. Pong (squash, raquete com massa)
![Pong](imagens/04-pong.png)

**Implementação.** A raquete não escolhe a posição: escolhe a **aceleração** (|u| ≤ 1), e há atrito. É um duplo integrador amortecido:
`v[k+1] = v[k] + u − 0,08·v[k]`, `p[k+1] = p[k] + v[k+1]`. A bola acelera 4% a cada rebatida.

**Bots.**
- **P, PD e PID "seguidores":** a referência é a altura **atual** da bola.
- **PD + predição:** feedforward. Calcula com os quiques onde a bola vai chegar e usa esse ponto como referência.
- **Tempo mínimo:** o controle bang-bang ótimo do duplo integrador, que acelera no máximo e freia no ponto exato.
- **Rede neural 7→10→1**, que recebe a bola e a raquete, mas **não** a predição.

**Desafios.** A bola acelerava para sempre e o jogo virava impossível; limitei a 16 px/frame. A lição principal: **o problema era a referência, não o ganho.** Mais termos (o I do PID) não resolvem um erro de atraso. Com a referência certa, até o PD simples zera.

### 5. Pêndulo invertido (CartPole)
![Pêndulo](imagens/05-pendulo.png)

**Implementação.** A física clássica de Barto, Sutton e Anderson (1983), com integração de Euler a 50 Hz e força limitada a ±10 N. A cada 2–4 s, um **peteleco** aleatório na haste. É o mesmo problema de um robô equilibrista, só que em 1D.

**Bots.**
- **Liga-desliga.**
- **PD só no ângulo:** equilibra, mas o carrinho sai andando até a borda.
- **PD ângulo + PD posição:** repare no sinal; para voltar à esquerda, o carrinho primeiro vai para a direita. É um sistema de **fase não mínima**.
- **LQR:** modelo linearizado, discretizado, com a equação de Riccati resolvida por iteração em NumPy.
- **Rede neural 4→6→1.**

**Desafios.** O LQR com pesos "padrão" (Q = diag(1, 1, 10, 1)) segurava o carrinho no centro, mas **caía com petelecos fortes**. Penalizar mais o ângulo e a velocidade angular (Q = diag(1, 1, 100, 10)) deixou o controle robusto. A rede foi treinada com petelecos mais fortes do que os do teste padrão, mesmo assim não aguenta os de 1,8 rad/s.

### 6. 2048
![2048](imagens/06-2048.png)

**Implementação.** O tabuleiro é uma tupla de 16 expoentes, com os movimentos das 65 536 linhas possíveis **pré-calculados numa tabela**. Sem isso, a busca em Python ficava lenta demais.

**Bots.** Aleatório, regra do canto, guloso, **Monte Carlo** (simula partidas aleatórias para cada jogada) e **expectimax** (máximo nas jogadas do bot, média ponderada 90%/10% nas peças novas, e uma heurística em forma de "cobra" nas folhas).

**Desafios.** Aqui não há controle: é decisão sob incerteza. Ainda não fiz uma versão com machine learning (o próximo passo é uma rede n-tupla com TD-learning).

---

## Resultados (mundos que nenhum bot viu no treino)

| Jogo | Melhor controle / modelo | Machine learning | Tempo de treino do ML |
|---|---|---|---|
| Dinossauro | modelo físico: **50/50** mundos | rede neural: **50/50** | 63 s |
| Galinha | planejador MPC: **155** travessias, **0** mortes | Q-learning: 79 travessias, 5,6 mortes | 400 partidas |
| Flappy | preditivo: **300/300** canos em 20/20 | rede neural: 271 canos, zerou 10/20 | 99 s |
| Pong | PD + predição: **200/200** em 20/20 | rede neural: 54 rebatidas | 66 s |
| Pêndulo (peteleco 1,8 rad/s) | LQR (Q pesa ângulo): **20/20** | rede neural: 0/20 | < 1 s |
| 2048 | expectimax: **41 013** pontos, chegou a 4096 | (sem ML ainda) | — |

<details><summary>Tabelas completas de cada jogo</summary>

**Dinossauro** (50 mundos; zerar = 12 000 frames): limiar fixo 0/50 · tempo até colisão 48/50 · modelo físico 50/50 · rede 50/50.

**Galinha** (20 partidas de 2000 tiques): só sobe 10,4 travessias e 983 mortes · reativo 95,2 e 9,6 · planejador 155 e 0 · Q-learning 79,4 e 5,6.

**Flappy** (20 mundos): liga-desliga 215 canos · PD Kd=0,5 180 · PD Kd=1 133 · PD Kd=2 42 · preditivo 300 (20/20) · rede 271 (10/20).

**Pong** (20 partidas): P 41 rebatidas · PD 22 · PID 21 · PD + predição 200 (20/20) · tempo mínimo 200 (20/20) · rede 54.

**Pêndulo** (20 partidas de 60 s, partidas zeradas com petelecos de 0,6 / 1,2 / 1,8 rad/s): liga-desliga 0/0/0 · PD no ângulo 0/0/0 · PD em cascata 20/20/14 · LQR padrão 20/20/0 · LQR pesando o ângulo 20/20/20 · rede 20/20/0.

**2048** (pontos médios): aleatório 1 101 · regra do canto 2 334 · guloso 2 748 · expectimax prof. 1 9 808 · Monte Carlo 12 825 · expectimax prof. 2 41 013.

Os números exatos estão nos `resultados_*.csv` de cada pasta, e as curvas de treino nos `treino_*.csv`.
</details>

## O que aprendi

1. **Com um bom modelo, o controle clássico ganha sem treinar.** Em todos os jogos com física conhecida, o melhor bot foi um controlador ou uma busca que usa o modelo, e ficou pronto na hora.
2. **A referência importa mais que o ganho.** No Pong, nenhum ajuste de P, D ou I salvou o seguidor; prever o ponto de chegada resolveu.
3. **A teoria tem pré-requisitos.** O PD piorou o Flappy porque o atuador é um pulso, não um sinal contínuo.
4. **O LQR é ótimo para o custo que você escolhe,** não para qualquer cenário. Mudar a matriz Q mudou tudo.
5. **O ML aprende sem saber a física e empata onde o problema é simples.** Fica para trás onde é preciso prever (Pong), aguentar perturbações que não viu (pêndulo) ou enxergar mais longe (galinha).
6. **Começar simples deixa medir.** Foi exatamente o que faltou na primeira tentativa com o Blasphemous.

**Próximo degrau:** um mini-chefe 2D feito por mim, com ataques e janelas de punição, para testar regras, Q-learning e PPO milhares de vezes mais rápido que no jogo real. Depois disso, a Crescencia. As ideias estão em [`IDEIAS.md`](IDEIAS.md).

---

## Como rodar

**Windows:**
1. `0_instalar.bat`: instala o NumPy e o Matplotlib.
2. `abrir_no_navegador.bat`: todos os jogos com os bots no navegador.
3. `dino_ver_bots.bat`: o dinossauro numa janela tkinter, com os 4 bots correndo juntos.
4. `comparar_todos.bat`: roda os bots em mundos novos e gera os `resultados_*.csv` (separados por `;`, abrem direto no Excel).
5. `treinar_ml.bat`: treina de novo todas as redes e o Q-learning.

**Qualquer sistema:**
```bash
pip install numpy matplotlib
python 01-dino/comparar.py          # (e o mesmo para cada pasta)
python 03-flappy/ml.py              # treina a rede do Flappy
python docs/montar.py               # atualiza a página com pesos e resultados novos
python imagens/gerar_imagens.py     # regera as imagens de comparação
```

## Estrutura

```
01-dino/      dino.py (jogo) · bots.py · ml.py (neuroevolução) · comparar.py · ver.py (janela tkinter)
02-galinha/   galinha.py · bots.py · ql.py (Q-learning) · comparar.py
03-flappy/    flappy.py · bots.py · ml.py · comparar.py
04-pong/      pong.py · bots.py · ml.py · comparar.py
05-pendulo/   pendulo.py · bots.py (inclui o LQR) · ml.py · comparar.py
06-2048/      jogo2048.py · bots.py · comparar.py
comum/        neuro.py: rede neural + algoritmo genético (NumPy) usados nos jogos 3, 4 e 5
docs/         página com todos os jogos (modelo.html + montar.py → index.html)
imagens/      gerar_imagens.py + as imagens de comparação
IDEIAS.md     próximos jogos e experimentos
```
