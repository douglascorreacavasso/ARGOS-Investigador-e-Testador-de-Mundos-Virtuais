# Pesquisa técnica e seleção — ARGOS
Consulta em 17/12/2026. Referências públicas; não são bibliotecas vendorizadas. A decisão de integrar depende de compatibilidade, licenciamento da revisão selecionada, instalação e teste independente. O pacote usa apenas código próprio e bibliotecas instaladas; não copia fontes de terceiros.

| Fonte e referência | Técnica relevante | Decisão e estado |
|---|---|---|
| [iv4XR framework](https://github.com/iv4xr-project/iv4xr-framework), [projeto europeu](https://iv4xr.testar.org/), [CORDIS](https://cordis.europa.eu/project/id/856716) | Agentes funcionais para investigar XR e observar/controlar o alvo | Arquitetura inspiradora; futura ponte Java. Exige adaptador. |
| [aplib](https://github.com/iv4xr-project/aplib), [tutorial de jogos](https://iv4xr-project.github.io/aplib/docs/iv4xr/testinggame.html) | Objetivos e táticas, world model, navegação | Piloto com mundo de referência; não integrado. |
| [Hypothesis](https://hypothesis.readthedocs.io/en/latest/stateful.html), [PyPI](https://pypi.org/project/hypothesis/) | Máquinas de estado, geração de ações e redução de exemplos | Próxima integração. Redução própria já implementada; Hypothesis não instalado no teste. |
| [Unity ML-Agents](https://unity-technologies.github.io/ml-agents/Installation/) | Agentes e treinamento com SDK Unity e Python | Futuro adaptador Unity; aprender estratégias com recompensa por novidade, não premiar apenas exploração. |
| [TESTAR/iv4XR](https://github.com/iv4xr-project/TESTAR_iv4xr) | Exploração de interface sem roteiro rígido | Plugin candidato, comparar com Playwright; não integrado. |
| [Playwright](https://playwright.dev/docs/trace-viewer) | Traces, snapshots, captura e interação | Implementado e testado com Chromium e HTML autocontido, dois viewports. |
| [OpenCV](https://docs.opencv.org/4.x/de/da9/tutorial_template_matching.html) | Correspondência de regiões de imagem | Comparador de diferença de pixels implementado com OpenCV; template matching futuro. |
| [SikuliX/Oculix](https://docs.oculix.org/) | Automação visual por imagens de referência | Candidato para interfaces desktop sem API; exigir área permitida e confirmação. |
| [Godot](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html) | Execução headless e automação | Adaptador nativo Godot, eventos e snapshots; ainda não implementado. |
| [Unreal Engine](https://dev.epicgames.com/documentation/unreal-engine/automation-test-framework-in-unreal-engine) | Automação funcional e estresse | Importar relatórios e executar testes via plugin aprovado; futuro. |
| [MuJoCo](https://mujoco.readthedocs.io/en/stable/computation/) | Detecção de colisões e dinâmica | Referência futura de física independente; não instalado. |
| [SciPy spatial](https://docs.scipy.org/doc/scipy/reference/spatial.html) | KDTree, vizinhança, estruturas espaciais | Otimizar candidatos de proximidade para cenas grandes; AABB atual quadrático. |
| [ROS 2/Webots](https://repo.test.ros2.org/en/jazzy/Tutorials/Advanced/Simulators/Webots/Setting-Up-Simulation-Webots-Basic.html) | Robôs virtuais, sensores e controle simulado | Futuro ROBOFICINA: somente simulação antes de hardware. |
| [Khronos OpenXR CTS](https://registry.khronos.org/OpenXR/conformance/cts_usage.html) | Conformidade de runtime OpenXR | Teste de infraestrutura XR separado da lógica do jogo. |
| [OpenTelemetry](https://opentelemetry.io/docs/) | Logs, traces, métricas correlacionadas | Futuro correlacionar execução, versão, agente e frame. |
| [Utrecht University — Automated Game Testing With Online Search Agent and Model Construction](https://research-portal.uu.nl/en/publications/automated-game-testing-with-online-search-agent-and-model-constru/) | Busca online com modelagem durante a exploração | Adotar grafo de estados descobertos, não assumir mapa completo em mundos reais. |
| [Zenodo — Search-based automated play testing](https://zenodo.org/records/5140432) | Geração de testes por modelos e busca | Usar objetivos e caminhos como unidades de exploração. |
| [University of Hong Kong — Metamorphic Testing](https://hub.hku.hk/handle/10722/254895) | Relações esperadas entre entradas transformadas | Piloto próprio de espelhamento de mapa implementado; estender a escala, translação e passo temporal quando forem invariantes do alvo. |
| [Inspector, arXiv:2207.08379](https://arxiv.org/abs/2207.08379) | Investigação visual por pixels sem integração profunda | Pesquisa para futura exploração visual; ainda não reproduzida. |
| [ACM — Towards automated video game testing](https://doi.org/10.1145/3524494.3527627) | Lacunas entre pesquisas e necessidades da indústria | Exigir validação com jogos reais e revisão humana; não confundir cobertura com jogabilidade. |

## Cruzamentos prioritários

1. **iv4XR + Hypothesis + grafo ARGOS**: agentes orientados por objetivos, sequências geradas por propriedades e busca de contraexemplos minimizados. A regra de negócio vem de fonte independente do alvo.
2. **Playwright + OpenCV + CIS/OTA**: ação observável, captura antes/depois, mapas de diferença e análise de regiões. Evidência visual é um indicador, não uma confirmação semântica.
3. **ML-Agents + ONÍRIA + MNEMOS**: simulação de possíveis ações e aprendizagem de estratégias de exploração; comparar contra BFS e aleatório por orçamento idêntico. Nenhum aprendizado real foi treinado nesta entrega.
4. **MuJoCo + CINÉTICA + MATERIA**: referência de contatos, deformações e estabilidade, com unidades, tolerâncias, frame e passo temporal explícitos.
5. **Godot/Unity/Unreal + ÂNIMA**: instrumentar navegação, esqueleto, estados de animação e hitboxes por engine, com replay.
6. **OpenTelemetry + CERBERUS/PTSA**: correlação de falhas com versões, gate de regressão, logs e evidências; ARGOS não substitui auditoria universal.

## Licenças e manutenção
Antes de distribuir um plugin, registrar versão/commit, licença do código e dependências, avisos de atribuição, restrições de engine, fontes de modelos e dados, hash dos binários e versão mínima. A documentação pública não concede direito automático de redistribuir ativos, jogos, modelos ou marcas. Reavaliar manutenção e compatibilidade no momento da integração; nenhum número de versão de biblioteca não testada é declarado homologado.
