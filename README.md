# ARGOS — Investigador e Testador de Mundos Virtuais

Idealização e direção: Douglas Corrêa Cavasso. Prioridade altíssima.

## Objetivo
Investigar autonomamente mundos virtuais 2D/3D, jogos e simulações, procurando falhas de colisão, acessibilidade, regras, comportamento, física e interfaces. Reproduzir achados, registrar evidências e retestar correções. ARGOS investiga; CERBERUS valida transversalmente. Alvos prioritários: PLAYER, Studio Games, XODÓ, CAIN, MYSITE e ORIGAMI.

## Estado da publicação — 17/12/2026
Repositório público existente, encontrado vazio. Primeira publicação documental e de módulos candidatos, a partir da versão local 0.4.0, sem criar duplicata. O pacote local integral contém 14 bancadas e 49 testes; a suíte local foi reexecutada com 49/49 aprovados. Isso não é homologação do conteúdo remoto nem dos jogos reais. Não existe instalador Windows aprovado. A publicação integral do pacote, binários, capturas e interface permanece pendente até confirmação de transferência.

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
