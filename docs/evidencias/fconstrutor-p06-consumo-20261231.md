# Evidência de reuso FCONSTRUTOR P06 (candidato civil)

O módulo próprio `argos/geometry.py` blob ca42a5f8023a2adc6de90a86473278434ecaf80f foi reutilizado byte a byte na validação geométrica virtual de estações de uma oficina simulada. O consumidor verificou limites da sala e sobreposição AABB, antes de simular eventos. Esta é uma prova de reuso consultivo, não avaliação física de segurança.

Observações reproduzíveis em dados sintéticos:
- A validação de modelo rejeitou layouts com estações fora da área e sobreposição, rejeitando também a entrada inválida.
- Layouts em linha, L e U passaram pelo consumidor. O smoke desktop oculto do aplicativo exercitou atualização do mapa, seleção da alternativa e indicadores; 9 verificações no total.
- A suíte do consumidor passou 37/37 testes; 4 cenários ×50 sementes e 5 alternativas ×50 sementes tiveram conservação. O simulador DES é implementação local separada, não atribuído ao ARGOS.

Aprendizado de integração: manter geometria declarada e tempo de transferência como variáveis independentes; não inferir tempo ou propriedade do ambiente físico de uma interseção AABB; fronteiras e semântica do contato precisam ficar documentadas. Não modificar o módulo pinado para obter resultados específicos de um cenário.

O manifesto do candidato em fonte é SHA256 bd14c934d97ffdd7a91b5cdc3e66684455a846fbf473262e499af26eedd99389. Este registro não anexa fonte do novo programa, ativos, perfil, dados pessoais ou de produção. Repositório de programa não foi publicado. Não há autorização de controle real.
