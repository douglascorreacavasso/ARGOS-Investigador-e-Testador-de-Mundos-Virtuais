# Arquitetura funcional completa proposta

ARGOS é um motor independente e uma aplicação desktop. Seu contrato principal é observar, agir e comparar com regras independentes. O motor não altera o código do alvo, não publica dados e não aprova uma correção sem reexecutar testes. Os módulos lógicos abaixo não são necessariamente processos separados.

```
Desktop / CLI / SDK local
         |
Gerente de investigação -> orçamento, semente, permissões
         |
Exploradores -> planejador / exploração aleatória / estratégia híbrida / enxame
         |
Adaptador -> reset / ação / observação -> alvo isolado
         |
Oráculos de regras, geometria, física, visual, interface
         |
Achados -> replay -> redução -> classificação -> evidência com hash
         |
SQLite / comparação de versão / exportação -> CERBERUS e PTSA
```

| Módulo lógico | Responsabilidade | Implementação v0.2 / evolução |
|---|---|---|
| Core | Sessões, estratégia, semente e orçamento | engine.py; orçamento primário separado de replay |
| Explorer | Explorar estados e ações | BFS, random, hybrid; grade conhecida |
| Vision | Comparar aparência | vision.py, OpenCV diferença de pixels; futura segmentação |
| Navigator | Acessibilidade, rotas e regiões | world.py BFS; futuras navmeshes e exploração parcial |
| Collision | Limites, paredes e candidatos | engine.py, geometry.py; CCD e malhas ainda não |
| Physics | Energia, gravidade, restrições e contatos | somente finitude e regras simples; motor externo futuro |
| Geometry | Integridade, escala, caixas e malhas | AABB estático; sem teste de triângulos |
| Behavior | Objetivos, travamentos e transições | congelamento/teleporte no demo; NPCs reais futuros |
| Rules | Propriedades e oráculos | score, saúde, movimento, objetivos no modelo |
| Stress | Campanhas por orçamento | CLI e 100 sementes; benchmark prolongado futuro |
| Mutation | Variação e falhas artificiais | 7 defeitos e espelhamento; geradores Hypothesis futuros |
| Swarm | Agentes independentes | swarm.py, 1–16, quatro threads concorrentes no máximo; sem aceleração garantida |
| Memory | Histórico de experiências | store.py, SQLite, hash deduplicado |
| Learning | Aprender estratégia com experiência | planejado: avaliação offline, depois treinamento |
| Replay | Reexecutar sequência | engine.py, reset + ações; redução por remoção limitada |
| Regression | Comparar resultados | engine.py, comparabilidade e gate; requer versões do alvo futuras |
| Evidence | Provas de execução | JSON + SHA-256, browser trace, screenshots reais |
| Validator | Decisão independente | passed/failed/inconclusive no escopo da grade; sem certificação |
| Bridge | Contrato de observação e ações | HTTP loopback, exemplo real; não é plug-in de engine |
| Laboratory | Bancadas e didática | 4 abas Tkinter; CLI para extensões |

## Contrato e dados

- Coordenadas inteiras x,y,z em grade, `S` início, `G` objetivo obrigatório, `#` obstáculo, `.` livre. Um único início; podem existir zero ou vários objetivos. Ações cardinais; mapa de uma camada restringe z. O adaptador fornece estado após `reset(seed)` e `step(action)`.
- Ponte POST `/reset` com `schema_version:1,seed:int`; `/step` com `schema_version:1,action:[dx,dy,dz]`. Resposta conforme `contracts/observation.schema.json`. Implementar sessões isoladas antes de concorrência externa; não há autenticação na demo.
- Futuro contrato v2: `target_id`, `build_hash`, `scene_id`, `session_id`, `tick`, `dt`, unidades SI, entidades com IDs estáveis, transformações, velocidades, colisores, recursos, eventos, câmera, objetivos, ações possíveis, capacidade de snapshot/restore e indicação do que é observável.
- Relatório: semente, estratégia, orçamento, cobertura, achados, sequência por episódio, mapa de referência, hash SHA-256. Hash é integridade, não assinatura de origem. Em produção, adicionar hash do executável, regras versionadas, versões dos adaptadores, hardware e timestamps.
- Cobertura: células alcançáveis visitadas / total BFS; transições testadas / pares estado-ação possíveis na grade. Não equivale à cobertura de código, física, estados ocultos, níveis ou experiência do jogador.
- Resultado: `failed` se oráculo violado; `passed` apenas quando não há achados e cobertura de transições atinge 100%; `inconclusive` se cobertura insuficiente. Em alvos reais, gate deve incluir requisitos e limites de risco próprios.
- Achados estáticos são separados dos de execução; candidatos AABB não são confirmados por malha. Contato de faces não conta como sobreposição positiva. O oráculo de movimento não aceita teleporte intencional: configurar regras específicas antes de usar em jogos com poderes especiais.

## Bancadas previstas

Central de investigação (alvo e campanha); exploração 2D e 3D (mapa, regiões, cobertura); física (contatos, forças); geometria (malhas, transformações); comportamento (NPCs e criaturas); regras (editor de propriedades); visual (imagens alinhadas e heatmap); interfaces (desktop/mobile); estresse (campanhas); enxame (agentes e seeds); replay (linha temporal); regressão (comparação); banco de experiências (consulta e exportação); relatórios (provas e revisão); modo aula (experimentos guiados). Na v0.2 existem 4 abas, com funções de exploração, geometria, memória/regressão e instruções; as outras são propostas ou CLI.

## Integrações futuras do ecossistema

| Alvo | Instrumentação / teste de aceite |
|---|---|
| PLAYER / Studio Games | Engine adapter, ações, navmesh, níveis, colisões, hitboxes, eventos, câmera; verificar caminhos válidos e regras do jogo. |
| XODÓ | Articulações, limites, pontos de conexão, IDs e versões de corpos; testar atravessamentos e continuidade de evolução; respeitar contatos permitidos. |
| CAIN / CAIN Autotelic | Estados de mundo, experiências, sementes, eventos e novidade; testar invariantes, estabilidade e reprodutibilidade estatística, não criatividade por regra rígida. |
| MYSITE | Servidor local autorizado, navegador, viewports, DOM, navegação, jogos, vídeo/canvas; verificar login de teste, menus, largura, controles e erros JS. |
| ORIGAMI | Triângulos, espessura, camadas, adjacência e ângulo de dobra; teste temporal de autointerseção exceto contatos legítimos. |
| ROBOFICINA / CINÉTICA / ÂNIMA | Simulação, articulação, contato, movimento e sensores; sem comandos de hardware físico. |
| Mesa3D / HEFESTO / MATERIA | Unidades, dimensões, geometria, tolerâncias e restrições; evitar inferir resistência sem modelo validado. |
| OTA / OCROTA / VOTRA / CIS / ÍRIS | Observação visual e espacial, segmentação e comparação; calibrar erro e preservar referência original. |
| MRC / MNEMOS / ONÍRIA | Padrões de falhas, memória e previsão; sinais consultivos, não substituem oráculos. |
| CERBERUS / PTSA | ARGOS fornece testes e evidências de mundos interativos; CERBERUS aplica gates transversais e auditoria. |
| Arquiteto Infinity | Solicitar campanhas e receber evidências; correção permanece com o responsável pelo alvo. |

## Segurança e isolamento

Alvos só com autorização, local de teste, dados fictícios, sem credenciais reais; limites de tempo, passos e disco; isolamento por processo para adaptadores externos; não executar arquivos importados como código sem autorização. A ponte só permite 127.0.0.1 e bloqueia redirects/proxy; não constitui sandbox de segurança. O browser offline usa HTML autocontido, não um isolamento absoluto de arquivos não confiáveis. Preservar dados locais e exigir consentimento para limpeza e eventual publicação. Atualizador futuro somente com assinatura, hash e rollback.
