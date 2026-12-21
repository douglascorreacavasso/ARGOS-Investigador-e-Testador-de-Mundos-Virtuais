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
