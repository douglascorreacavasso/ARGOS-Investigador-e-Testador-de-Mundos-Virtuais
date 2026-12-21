# ARGOS 0.7.0-alpha.1 — rodadas 1/5 e 2/5 (21/12/2026)

Idealização e direção: Douglas Corrêa Cavasso. Base: 4d92486 (candidato V0.5).
A main e a branch V0.5 não são substituídas. A V0.4 privada foi recuperada intacta (138 entradas do manifesto verificadas). O ZIP V0.5 integral não estava disponível na Biblioteca; sua bancada triangular foi reintegrada com o motor efetivamente publicado.

## Rodada 1 — geometria e navegação

- `argos.solid.audit(scene)`: contrato v1 de malhas indexadas de V0.5; amplia pares adjacentes por recorte de arestas contra triângulos. Contato fora do vértice/aresta em comum é achado. Casca simples orientada, fechada, conectada, com links de vértice manifold e sem autointersecção é requisito para contenção por ângulo sólido orientado. Contenção em qualquer direção ou contato é falha; malhas abertas, inconsistentes ou orçamento insuficiente podem ser inconclusivas. Não repara os objetos.
- `argos.navigation.audit(scene)`: contrato `{"schema_version":1,"world":{"layers":[["S..",".#G"],["...","..."]]},"alternative_budget":20}`. A* ortogonal em XYZ, caminho mínimo unitário, alternativas por bloqueio de uma aresta do caminho, regiões inalcançáveis por componentes. Não é navmesh sobre malha contínua.
- AABB analítico de 100 pares de cubos com semente 73: 0 divergências na relação de contenção/contato/separação; apenas dados sintéticos.

## Rodada 2 — dinâmica, física e aprendizado de risco

- `argos.dynamics.audit(scene)`: dois corpos, mesmo intervalo temporal, amostragem diferente aceita, posição XYZ interpolada linearmente. Tipos sphere (radius), aabb (min/max locais), mesh (vertices/faces locais); pares esfera-esfera, esfera-AABB, AABB-AABB, malha-malha. Calcula primeiro contato por intervalo, inclusive atravessamento entre amostras; malhas usam SAT temporal de translação. Contato/tangência conta como achado; não há resposta física, deformação, rotação ou contenção dinâmica volumétrica. Pares mistos mesh/sphere ou mesh/box ainda não suportados.
- `argos.kinematics.audit(scene)`: amostras t/position/velocity verificadas contra aceleração constante e tolerâncias separadas. Não é um solver de física.
- `argos.adaptive.investigate(world,factory,seed,budget,memory,strategy)`: seleção de transições inéditas por taxa empírica de falhas, exploração e custo de rota, comparável à seleção uniforme; replay e tentativas contam no mesmo orçamento. Memória versionada por categoria, sem treinamento neural. Trabalha em mapa conhecido. Reutilização de memória no workbench privado com escrita atômica em arquivo JSON local.
- Benchmark sintético: 20 sementes / método, 80 ações totais cada, mesmo mapa e defeito; memória prévia treinada com uma outra semente no mesmo mapa. Uniforme detectou parede em 15/20, adaptativo em 20/20, adaptativo com memória em 20/20. Média de ações até primeira falha, condicionada à detecção: 40,4 / 3,45 / 1. Não demonstra generalização para jogos reais. Leia dados em `evidence/v07/adaptive-ab.json`.

## Uso
Python 3.10+, NumPy, Trimesh e SciPy para regressão publicada.
```sh
python -m unittest discover -s tests -v
python -c "from argos import solid; print(solid.audit(solid.demo()))"
python -c "from argos import dynamics; print(dynamics.audit(dynamics.demo()))"
```
A interface privada recuperada contém 19 bancadas: 14 originais, Triângulos reintegrada, Sólidos, Navegação, Dinâmica e Aprendizado. Inclui importação/exportação, exemplos e auditorias locais. Não se publica a captura privada ou seu pacote integral no repositório público nesta etapa.

## Gates remanescentes
Continuam pendentes: navmesh contínua/rotacional/articulada, solver físico independente, validação em malhas de produção e alvos reais; integração CERBERUS e outros programas (rodada 3); instalador EXE único, atualização/rollback, testes Windows/macOS e stress (rodadas 4/5); PTSA integral. Os laudos são evidências de execução, não certificação.

## Fechamento de evidências
- 68 testes portáveis do núcleo aprovados (20 do repositório candidato anterior + 48 novos); 120 testes cumulativos do pacote privado (incluindo as 49 verificações da V0.4, 20 anteriores do repositório e 3 novos testes de controladores, memória e HTTP). Baterias locais Linux, não CI Windows.
- 19 bancadas exercitadas no Chromium 158 via HTTP loopback real, zero erros JavaScript, seis verificações adicionais (importação/exportação nas quatro bancadas geométricas/dinâmicas, cinemática saudável e memória persistida). Capturas reais no ZIP privado. Logs `evidence/v07/full-tests.txt` e `evidence/v07/ui-tests.json`.
- Benchmark adicional em **dois mapas sintéticos diferentes do mapa de treino**, 10 sementes por mapa e 80 ações incluindo replay: detecção parede 19/20 uniforme, 20/20 adaptativo sem memória, 20/20 adaptativo com memória. Ações médias até primeira falha (condicional à detecção): 30,95 / 2,95 / 1. Ver `evidence/v07/adaptive-heldout.json`. Isso comprova transferência limitada de categorias para esses dois mapas artificiais, não generalização para produção.
- Dependências efetivamente usadas no Linux: NumPy 2.3.5, SciPy 1.17.0, Trimesh 5.2.5, OpenCV headless 5.1.0.95, Playwright 1.62.0; Chromium 158.0.8127.0. O executável Chromium pré-instalado não existia; o download oficial foi negado. Utilizada distribuição npm `@sparticuz/chromium` apenas no ambiente de teste, sem incorporá-la ao pacote de distribuição.
