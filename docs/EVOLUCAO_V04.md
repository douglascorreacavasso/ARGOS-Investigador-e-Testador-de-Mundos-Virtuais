# Rodada 0.4 — Investigação espacial verificável
## Decisão
Preservar a interface e o ícone aprováveis da v0.3, sem fork nem publicação. Priorizar importação de dados 3D em vez de mais telas demonstrativas. A integração de MuJoCo, Hypothesis e FCL permanece pendente: tentativa conjunta de instalação não resolveu Hypothesis. Referências técnicas consultadas: https://mujoco.readthedocs.io/en/stable/programming/simulation.html ; https://trimesh.org/trimesh.collision.html ; https://hypothesis.readthedocs.io/en/latest/stateful.html . Trimesh já disponível foi utilizado para topologia.

## Contrato trajetória v1
JSON: schema_version=1, radius (m), tolerance (m), obstacles=[{id,min:[x,y,z],max:[x,y,z]}], samples=[{t (s),position:[x,y,z]}]. Tempo estritamente crescente. 2–2000 amostras, 1–200 sólidos, até 100000 pares. Para cada segmento, separar intervalos nos cruzamentos de planos da caixa, minimizar a função quadrática de distância euclidiana ao sólido, comparar com raio e tolerância. Registrar instante de distância mínima e se as duas extremidades estavam livres. Não é o instante de primeiro impacto. A sobreposição radial r−distância é limitada ao raio e não mede profundidade de escape de uma esfera dentro de caixa. A aprovação é restrita ao modelo interpolado. Não há dinâmica ou garantia sobre curvas não amostradas.

## Contrato malha v1
JSON: schema_version=1, vertices=[[x,y,z],...], faces=[[i,j,k],...], require_closed=true/false. Até 30000 vértices, 60000 faces. Sem reparação: arestas abertas, não-manifold, orientação inconsistente, faces degeneradas e duplicadas. Vértices não utilizados são métricas. Não implica ausência de autointerseção, validade volumétrica ou colisão entre malhas.

## Fluxo
Importar ou selecionar exemplo → validar contrato → auditar em XYZ/topologia → classificar violações → visualizar e exportar JSON + SHA-256 → correção externa → importar novamente sob mesmas condições. Gate independente CERBERUS/PTSA ainda não conectado.

## Evidências
49 testes (32 anteriores + 17 novos); teste parametrizado de 500 segmentos compara simetria, testemunha do mínimo e limite por amostragem. 14 abas renderizadas; importação de trajetória saudável e malha aberta; captura de referência saudável. Não são 500 jogos reais.

## Próxima rodada prioritária
1. Disponibilizar dependências licenciadas e versionadas e testar integração nativa Hypothesis, MuJoCo e FCL.
2. Colisão triângulo/triângulo com pares adjacentes filtrados, autointerseção e navegação em navmesh.
3. Adaptadores observação/controle para PLAYER, Studio Games, XODÓ, ORIGAMI e demais alvos; comparar versão antes/depois com mesma configuração.
4. Empacotar interface local real em desktop Windows, validar instalação/atualização/rollback, testar PTSA e preservar regressões.
