# ARGOS — Matriz de convergência tecnológica v0.3
Pesquisa pública em 17/12/2026. Nenhum repositório privado foi criado, alterado ou publicado. Links são fontes oficiais/repositórios candidatos, não dependências automaticamente instaladas. A decisão de integração exige versão fixada, teste, licença e análise transitiva; não equivale a autorização de redistribuição.

## Referências de mimetismo funcional
1. [Playwright UI Mode](https://playwright.dev/docs/test-ui-mode) e [Trace Viewer](https://playwright.dev/docs/trace-viewer): árvore de casos, ações, linha do tempo, estado anterior/posterior, imagens e diffs. Referência primária do fluxo de trabalho.
2. [AltTester Desktop](https://alttester.com/docs/desktop/latest/pages/overview.html): hierarquia de objetos, inspeção do alvo instrumentado. Referência funcional, não código reutilizado; produto com edições próprias.
3. [Allure Report](https://allurereport.org/docs/v3/configure/): painel de resultados, categorias, histórico, evidências e timelines.
4. [TESTAR](https://testar.org/download/): exploração sem roteiro fixo e configuração do sistema sob teste.
5. [Godot GdUnit4](https://github.com/godot-gdunit-labs/gdUnit4): árvore de testes, execução, reexecução, status e filtro.
Interface v0.3: implementação original HTML/CSS/JS local, reproduz padrões de organização e interação, não um fork literal nem cópia de identidade. Paleta própria e ícone preservado da v0.2.

## Repositórios candidatos e decisão de arquitetura
Legenda: **L** = usado no protótipo; **P1** = prioridade de integração; **P2** = expansão; **R** = referência, não incorporada. A coluna de integração é uma proposta, não declaração de mesclagem realizada.

| Projeto / fonte | Papel | Integração | Estado |
|---|---|---|---|
| [iv4XR](https://github.com/iv4xr-project/iv4xr-framework) | Testes de mundos por agentes | worker Java isolado com observação/ação/oráculo | P1 |
| [aplib](https://github.com/iv4xr-project/aplib) | Agentes táticos orientados por objetivos | reutilizar via worker iv4XR | P1 |
| [TESTAR_dev](https://github.com/TESTARtool/TESTAR_dev) | Exploração de GUI e modelo de estados | worker Java, resultados normalizados | P1 |
| [Hypothesis](https://github.com/HypothesisWorks/hypothesis) | Geração e redução de sequências | pacote Python, propriedades e máquinas de estado | P1 |
| [ML-Agents](https://github.com/Unity-Technologies/ml-agents) | Treinamento em Unity | adaptador Unity + worker de treinamento | P2 |
| [Gymnasium](https://github.com/Farama-Foundation/Gymnasium) | Contrato de ambientes RL | wrapper do contrato ARGOS | P1 |
| [MiniGrid](https://github.com/Farama-Foundation/Minigrid) | Mundos 2D de referência | benchmarks de cobertura | P1 |
| [Stable-Baselines3](https://github.com/DLR-RM/stable-baselines3) | PPO/DQN para exploração | worker separado, comparar com BFS | P2 |
| [Recast/Detour](https://github.com/recastnavigation/recastnavigation) | Navmesh, caminhos e consultas | worker C++ ou binding validado | P1 |
| [Trimesh](https://github.com/mikedh/trimesh) | Inspeção de malhas | Python, exemplo de malha aberta/fechada | L |
| [Playwright](https://github.com/microsoft/playwright) | Web e traces | Python, exemplos locais | L |
| [OpenCV](https://github.com/opencv/opencv) | Diferenças visuais | Python, imagens alinhadas | L |
| [GdUnit4](https://github.com/godot-gdunit-labs/gdUnit4) | Testes de cenas Godot | plugin de teste, importar JUnit | P1 |
| [Gua](https://github.com/gua-project/gua) | Automação semântica Godot/Unity | candidato a adaptador, maturidade a validar | P2 |
| [godot-stagehand](https://github.com/mrf/godot-stagehand) | Controle externo de cenas | candidato a ponte local, maturidade a validar | P2 |
| [Godot AI Playtest](https://github.com/marcushale/godot-ai-playtest) | JSON-RPC de estado e ações | avaliar contrato, maturidade a validar | P2 |
| [AltTester Unity SDK](https://github.com/alttester/AltTester-Unity-SDK) | Objetos de jogo e ações | integração separada, revisão GPL-3.0 | P2 |
| [Airtest](https://github.com/AirtestProject/Airtest) | Automação por imagem | worker de alvos autorizados | P1 |
| [Appium Inspector](https://github.com/appium/appium-inspector) | Inspeção de aplicações mobile | inspiração e integração por servidor Appium | P2 |
| [MuJoCo](https://github.com/google-deepmind/mujoco) | Contato, dinâmica e restrições | simulador de referência via Python | P1 |
| [Webots](https://github.com/cyberbotics/webots) | Robótica virtual | controlador e logs | P2 |
| [Allure Framework](https://github.com/allure-framework) | Relatórios independentes | exportação de formato compatível | P1 |
| [Glitchless](https://github.com/glitchless-gg/glitchless) | Telemetria de jogos e erros | candidato a instrumentação; validar dependência de serviços | P2 |
| [AI Game Testing System](https://github.com/raaaaaahulll/ai-game-testing-system) | Painel de cobertura e playtesting | referência experimental; verificar licença e maturidade | R |
| [Playtester](https://github.com/Preponderous-Software/playtester) | Agentes paralelos e automação visual | candidato experimental, verificar plataforma | P2 |

## Fontes, programas e pesquisas fora das páginas do GitHub
| Fonte oficial | O que aproveitar | Modo |
|---|---|---|
| [TESTAR — downloads](https://testar.org/download/) | Aplicativo pronto e manual de testes | baixar pacote oficial para benchmark |
| [Godot — download](https://godotengine.org/download/) | Editor e ambientes instrumentáveis, MIT | construir cenas com erros conhecidos |
| [AltTester — downloads](https://alttester.com/downloads/) | Inspector e SDK | referência visual e integração sob licença; Desktop não presumido aberto |
| [MuJoCo Studio](https://mujoco.readthedocs.io/en/stable/) | Inspeção de dinâmica | referência independente e worker |
| [Webots](https://cyberbotics.com/) | Simulação de robótica | alvo de validação e benchmarks |
| [Trimesh documentação](https://trimesh.org/install.html) | python-fcl opcional para consultas de colisão | broad phase AABB + narrow phase FCL (a implementar) |
| [Allure Report](https://allurereport.org/docs/v3/) | Relatório open-source, histórico local | compatibilidade de exportação; evitar armazenamento cloud |
| [Playwright Trace Viewer](https://playwright.dev/docs/trace-viewer) | Inspeção de trace | abrir evidência local |
| [Microsoft Research — Go-Explore 3D](https://www.microsoft.com/en-us/research/publication/go-explore-complex-3d-game-environments-for-automated-reachability-testing/) | Arquivo de checkpoints para cobertura | método a implementar e medir vs BFS |
| [Utrecht/estudo de busca online](https://onlinelibrary.wiley.com/doi/full/10.1002/stvr.70002) | Modelo de estados por exploração | algoritmo a avaliar |
| [UC eScholarship — Tuning Go-Explore](https://escholarship.org/uc/item/7wr6w16z) | Ajuste de exploração de fases | benchmark e seleção de estratégias |
| [CORDIS iv4XR](https://cordis.europa.eu/project/id/856716) | Contexto de pesquisa XR | requisitos e cenários |

## Cruzamentos e ordem de implantação
- iv4XR + aplib + Recast: agentes dirigidos por objetivos e comparação com navmesh. Contrato de estado e affordances, teste de acessibilidade com dimensão física do agente.
- Hypothesis + core: geração, shrinking e oráculos. Reproduzir seed, configuração, build e sequência; separar falhas estáticas/dinâmicas.
- TESTAR + Airtest + Playwright: semântica e visão; preferir árvore de objetos quando disponível, registrar ações e capturas. Alvos autorizados, nenhuma automação externa por padrão.
- Trimesh + FCL + MuJoCo: topologia, colisão estreita e dinâmica, respeitar contato previsto. Distinguir aproximação de prova geométrica.
- Gymnasium + SB3 + ML-Agents + Go-Explore: recompensar novidade e cobertura, não apenas vitória; comparar com exploração sistemática em conjunto de validação.
- Allure + OpenTelemetry (candidato futuro) + CERBERUS: resultados, traces, regressão e gate. PTSA define critérios; ARGOS fornece evidência.

## Contrato de integração
Cada adaptador declara motor, versão, build do alvo, unidades, coordenadas, capacidades (reset, snapshot, restore, action, observe, screenshot), tempo de execução e limites. `reset(seed)`, `observe()`, `step(action)` e `close()` são operações fundamentais. `snapshot/restore` só quando suportado. Worker com timeout, orçamento CPU/RAM/GPU e saída normalizada. Nunca aprovar com adaptador ausente ou cobertura insuficiente. Não embutir SDK GPL/proprietário até revisão de licença; preservar avisos, licenças e origem. Separação por processo não resolve automaticamente toda obrigação legal.

## Gate proposto
1. Baseline e defeitos conhecidos, 2. cobertura e falso positivo, 3. reprodução, 4. comparação de versões com mesmo alvo/configuração, 5. revisão independente, 6. PTSA, 7. instalador e rollback. Artefatos versionados, SHA-256, logs, imagens e relatório de limitações. Nenhum motor candidato é considerado integrado até teste funcional no alvo real.
