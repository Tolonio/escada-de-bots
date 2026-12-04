# Próximos degraus

Jogos escolhidos porque dá para comparar **controle clássico × preditivo × machine learning** em cada um, e porque cada um ensina algo que vai servir no Blasphemous.

## Controle (planta física, dá para modelar)
| Jogo | Por que é bom | Controladores para comparar |
|---|---|---|
| **Bola na viga** (ball and beam) | experimento clássico de laboratório de controle; planta instável de 4ª ordem | PD em cascata, LQR, lugar das raízes para projetar o compensador, rede neural |
| **Drone 2D / helicóptero** | dois motores, cascata atitude → posição (o mesmo do robô equilibrista, com um eixo a mais) | PID em cascata, LQR, MPC, neuroevolução |
| **Lunar Lander** | pousar com combustível limitado: controle ótimo de verdade | PD de altitude e atitude, tempo mínimo, MPC, RL (PPO) |
| **Carrinho seguidor de linha / corrida top-down** | o robô seguidor de linha no simulador | PID de direção, pure pursuit, Stanley, neuroevolução com sensores raycast |
| **Pêndulo duplo / swing-up** | balançar para subir e depois equilibrar: troca de controlador (energia → LQR) | controle por energia + LQR, RL |

## Estratégia e busca
| Jogo | Por que é bom |
|---|---|
| **Tetris** | heurística com pesos aprendidos (Cross-Entropy Method), um ML que dá para explicar |
| **Snake** | A* ou ciclo hamiltoniano (perfeito, mas lento) contra DQN (rápido, mas morre) |
| **2048 com aprendizado** | n-tuple network com TD-learning (o estado da arte que chega a 32768) |
| **Lig 4 / Damas** | minimax com poda alfa-beta contra MCTS |

## Ponte para o Blasphemous
| Degrau | O que treina para a Crescencia |
|---|---|
| **Geometry Dash / jogo de ritmo** | reagir a padrões com tempo certo, como os ataques da chefe |
| **"Bullet hell" simples** | desviar de projéteis com previsão de trajetória (o MPC do Pong e da galinha, em 2D) |
| **Mini-chefe 2D próprio** | um chefe com 4–5 ataques e janelas de punição: dá para testar o `attacks.json` (regras), Q-learning e PPO no mesmo ambiente, milhares de vezes mais rápido que o jogo real |

## Experimentos que valem um artigo
- **Ruído e atraso no sensor:** o Blasphemous lê a tela com atraso. Quanto atraso cada controlador aguenta antes de falhar? Hoje o modelo físico do dino e o LQR do pêndulo recebem o estado perfeito.
- **Curva de aprendizado × tempo de CPU** de cada ML, comparada com o tempo de projetar o controlador clássico.
- **Robustez:** treinar a rede num mundo e testar em outro (gravidade diferente, pássaro mais rápido).
