## Candidata 0.8.0-alpha.1 — rodadas 3/4 (21/12/2026)

[Resultados, limitações, instalação e continuidade](docs/EVOLUCAO_V08.md). Núcleo, adaptadores e gerenciamento de versões nesta branch; interface integral e artefatos dos outros projetos permanecem no pacote privado. Não representa V1.0 nem homologação Windows.

# ARGOS — Investigador e Testador de Mundos Virtuais

Idealização e direção: Douglas Corrêa Cavasso. Prioridade altíssima.

## Objetivo
Investigar autonomamente mundos virtuais 2D/3D, jogos e simulações, procurando falhas de colisão, acessibilidade, regras, comportamento, física e interfaces. Reproduzir achados, registrar evidências e retestar correções. ARGOS investiga; CERBERUS valida transversalmente. Alvos prioritários: PLAYER, Studio Games, XODÓ, CAIN, MYSITE e ORIGAMI.

## Estado da publicação — 17/12/2026
Repositório público existente, encontrado vazio. Primeira publicação documental e do núcleo v0.4.0, sem criar duplicata. O pacote local integral contém 14 bancadas e 49 testes; a suíte local foi reexecutada com 49/49 aprovados. Dez arquivos Python do núcleo e sete novos casos de teste foram publicados; os 11 blobs foram conferidos byte a byte por SHA Git com os arquivos locais. Os sete novos testes foram executados localmente, 7/7 aprovados. Isso não equivale a CI remota nem homologação dos jogos reais. Não existe instalador Windows aprovado. A publicação integral da GUI, arquivos restantes, mídias binárias e pacote distribuível permanece pendente.

- [Arquitetura v0.3](docs/ARQUITETURA_V03.md)
- [Matriz de tecnologias](docs/MATRIZ_V03.md)
- [Evolução v0.4](docs/EVOLUCAO_V04.md)
- [Documentação central](https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE)
- [Protocolo Universal](https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/main/PROTOCOLO.md)
- [PTSA](https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/main/PTSA_PROTOCOLO_V1.0.md)

## Distribuição
Programa para computador, processamento local. Python 3.10+ no protótipo. Windows é plataforma alvo, Linux é ambiente de teste; macOS não homologado. O portal raiz não inicia backend. O instalador único deverá instalar, atualizar, reparar e preservar dados, com rollback. Sem release binária anunciada nesta etapa.

## Continuidade
Preservar o pacote v0.4 original, a paleta azul abissal/âmbar/ciano e o olho investigador. Próximo foco: autointersecções de malha, navegação 3D, física real, adaptadores de observação/controle, regressão e homologação. Não declarar funcionalidade integrada sem teste efetivo.

## Executar o núcleo publicado
Na raiz do clone, com Python 3.10+:
```bash
python -m pip install numpy trimesh scipy
python -m examples.publication_demo
python -m unittest discover -s tests -v
```
Os exemplos usam mundos sintéticos. Consulte [estado da publicação](docs/PUBLICACAO.md) e [evidência local da suíte nova](evidence/publicacao/testes-nucleo.txt). A interface completa continua no pacote local v0.4. Não há download de instalador anunciado.

## Acervo central
[Ficha técnica 60 — ARGOS](https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/main/60%20-%20ARGOS.md).

## Candidato 0.7.0-alpha.1 — rodadas 1 e 2

Implementações incrementais de contenção/autointerseção, rotas XYZ discretas, colisão dinâmica por translação, auditoria cinemática e seleção adaptativa com memória. Veja [escopo, contratos, resultados e limitações](docs/EVOLUCAO_V06_V07.md). A branch principal permanece preservada; não há versão 1.0 ou instalador homologado.
