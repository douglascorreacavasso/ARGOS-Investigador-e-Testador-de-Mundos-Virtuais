# ARGOS: transferência controlada de memória entre campanhas

Incremento do explorador adaptativo real de `argos.adaptive`, não um novo
detector. O motor anterior já atualizava a frequência empírica de falhas por
categoria em uma execução. Esta API acrescenta coleta isolada, congelamento
da memória com revisão de relatório (hash), exportação e comparação direta
com o baseline adaptativo sem memória prévia.

```python
from argos.campaign_learning import train, save, load, compare

# Cada caso: (World, fábrica de adapter resetável, seed, orçamento de ações).
model = train(training_cases)
save(model, "campanha.json")  # não sobrescreve checkpoints
r = compare(load("campanha.json"), test_world, test_factory, 259, 110)
print(r["baseline"]["first_fault_step"], r["guided"]["first_fault_step"])
```

Campanhas de treino usam a seleção uniforme e só entram se limpas com
cobertura completa ou se todos os achados de runtime forem reproduzidos.
O holdout rejeita qualquer mapa de treino pelo hash da geometria; a execução
guiada pode atualizar sua memória de sessão, sem modificar o modelo congelado.
Nenhum detector, replay, orçamento, nem geometria original foi alterado.
“Sem achado” com cobertura incompleta continua inconclusivo.

`python -m unittest discover -s tests -p test_campaign_learning.py`:
seis mapas e sementes de ajuste, 12 mapas e sementes inéditos no holdout, cada um
com falha sintética de atravessar parede. O baseline adaptativo já encontrava
e reproduzia os 12 casos. Mediana para primeiro achado **3 → 2 ações**;
média 4,25 → 2,25; guiado encontrou antes em 12/12 nesta família sintética.
Controle sem falha com orçamento curto não recebe certificação de ausência.
Não testado em mundos externos, motores 3D, mecanismos físicos ou famílias de
falhas inéditas; números não demonstram generalização a essas condições.
