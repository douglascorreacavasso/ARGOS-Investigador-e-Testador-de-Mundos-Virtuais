# ARGOS núcleo 0.4.1-cain-r24 — candidato QA civil virtual

O núcleo publicado 0.4.0 é preservado. Entrada nova investigate_civil_fixture
executa investigate sistemático primeiro, com orçamento parcial pré-definido.
Somente se cobertura inconclusiva, CAIN R24 compõe testes de 1–2 transições ainda
não observadas no pequeno cenário virtual 2D sintético (até 16 células). O
receptor verifica cada transição contra o mundo de referência, executa Demo
local e usa o oráculo existente. Repete independentemente defeito injetado quando
há orçamento restante; passos de reprodução debitados. Sem adaptadores externos,
robôs, dispositivos, mundo real ou jogos arbitrários. Baseline, cobertura,
status e SHA permanecem separados; proposta não substitui resultado normal.

CAIN upstream vendorizado com manifesto SHA-256, Node local, limite de 1000
transições simbólicas por consulta e 20 tentativas. Orçamento real 1–500 passos.
Memória opcional db=... em SQLite separado com grafo CAIN R17 autêntico incluído
em R24, registra sucesso/erro de ampliar cobertura (não qualidade do jogo nem
treino neural). Ordenação par/single consulta pesos em sessões posteriores;
dedup por mundo/seed/teste. Sem dados de aplicações reais, nenhuma fusão.

Uso:
    python -m examples.publication_demo --cain-civil-fixture
    python -m unittest discover -s tests -v
Este núcleo não é a GUI integral; nenhuma instalação/GUI homologada.

Provas locais: 5/5 testes novos, CLI publicado executado, baseline idêntico,
normal aprovado não aciona CAIN; escopo 3D ou defeito não autorizado recusado;
falha de Node retorna cobertura baseline; memória separada. Colisão injetada
em fixture 4x4: orçamento total 80, normal 4 passos inconclusivo, CAIN detectou
wall_penetration e unexpected_transition, reprodução independente dentro de
66 passos totais. 6/7 testes antigos passaram, teste de malha exige trimesh
ausente no Python local; não instalar dependência no PC ativo, CI inclui.

Comparação exploração de mesmo orçamento total 80 passos (26 normal e
remanescente CAIN), 5 sementes novas/fixtures 4x4:
404: 51.92% normal -> 61.54% CAIN (77 passos);
723: 57.69% -> 69.23% (80);
987: 50.00% -> 61.67% (79);
1103: 66.67% -> 83.33% (76);
1627: 50.00% -> 63.46% (80).
5/5 coberturas superiores, média 55.26% -> 67.85% (+12.59pp), todos ainda
inconclusivos (não declarar passagem de jogo). Escopo apenas fixtures sintéticos,
sem vantagem universal; custo simbólico e de Node não equiparado a passos
de exploração. Nenhum teste de hardware/colisão física.

Base remota main 554f61e, clone local antigo inicial preservado; nenhuma
instalação registrada e publicação integral GUI continua pendente.
