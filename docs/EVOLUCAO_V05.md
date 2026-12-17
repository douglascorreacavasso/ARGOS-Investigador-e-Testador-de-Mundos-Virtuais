# ARGOS v0.5 — candidato de colisão estática entre superfícies triangulares

Base local integral v0.4: 49/49 testes reexecutados. Novo motor `argos/mesh_collision.py` combina AABB vetorizada e SAT com normais de faces, produtos cruzados de arestas e normais no plano. Inclui contatos coplanares, faces degeneradas, orçamento e laudo SHA-256.

## Contrato
schema_version: 1; mesh_a: {vertices:[[x,y,z],...],faces:[[i,j,k],...]}; mesh_b opcional; tolerance 1e-10–0.01; pair_budget 1–200000. Até 6000 faces por malha. Sem mesh_b, testa pares sem índice compartilhado. Contato dentro da tolerância conta como achado. Degenerescência sem achado ou interrupção por orçamento = inconclusivo. Até 200 achados, com complete:false quando o limite interrompe a busca.

## Evidência e escopo
Pacote local completo v0.5: 63/63 testes (49 anteriores + 14 novos), 120 pares aleatórios com invariância por simetria, translação e orientação. 15 bancadas renderizadas e testadas com Chromium e transporte HTTP local de teste. Nova aba Triângulos com importação, exemplos e exportação. Esta branch transfere o motor e 13 testes independentes do workbench; a GUI integral e o teste de rota permanecem no ZIP local. Não é execução CI remota nem homologação.

## Pendências
Contenção de sólidos, faces adjacentes, dinâmica, validação geométrica independente, navegação 3D, integração real e aprendizado. Candidato local de empacotamento Windows não compilado. Sem homologação de instalador, atualização, rollback ou PTSA integral. Preservar main até revisão do candidato.
