# ARGOS 0.8.0-alpha.1 — rodadas 3/5 e 4/5
21/12/2026 • Idealização e direção: Douglas Corrêa Cavasso.

## Escopo e resultados reais
A versão anterior foi restaurada pelo pacote íntegro (207 hashes); mantém as 19 bancadas, a identidade e os motores anteriores. Os adaptadores são somente de leitura: não modificam, executam ou controlam os programas de origem. Relatórios incluem SHA-256 do arquivo de entrada, resultado e escopo. Os achados são evidências para investigação; não são homologação do aplicativo ou prova de defeito quando o contato é intencional.

| Projeto | Evidência | Resultado restrito |
|---|---|---|
| PLAYER | exemplo 3D nativo | aprovado: marcos e caixas estáticas |
| Studio Games | template platform-long nativo | aprovado: caixas e marcos de layout |
| XODÓ | mundo m0_0 nativo | inconclusivo: 81 objetos não representados pelo adaptador |
| ORIGAMI | máscaras gato, raposa, lobo | 3, 22, 25 contatos de faces não adjacentes (revisar intencionalidade) |
| Mesa3D | suporte L STL | 33 achados de topologia e superfícies |
| ROBOFICINA | botão triangular STL | 8 sobreposições adjacentes |
| CAIN | simulação própria, 60 quadros × 20 corpos | 1.200 observações dentro dos limites; teste nativo adicional 1.201 passos, 80 corpos e 71.390 contatos |
| CINÉTICA | contrato sintético de trajetória | aprovado no contrato; acesso a modelo real pendente |
| CERBERUS | versão 0.3.0 recuperada, hash do acervo verificado | 10 contratos válidos e 1 inválido rejeitado; verificação de hash ARGOS rejeita adulteração |

## Rastreabilidade dos artefatos
- PLAYER: commit e171270929d63c7fcae5c1fa6954a90b3509751c, exemplos/modelos_v2/3d.json.
- Studio Games: 3141360edb007e536148d59ea9274dffc15b1c74, assets/templates/platform-long.studio-template.json.
- Studio-XODO: a183770fa9eaa242886ed5da1d8c1837edbf078b, mundos/m0_0.json.
- ORIGAMI: 12a9103397de6d972a4decd6bf87db35c7ddf42f, dados/mascaras_fixadas_v15.js; três registros extraídos, serializados individualmente.
- Mesa3D: ab1e3bdeca1e79a15e5e96e1effd7b97fb05661c, PROGRAMA/SIMULACAO/06_suporte_L.stl.
- ROBOFICINA: c1333d5c8716d65e92a159e88af18828766bc1e7, PROGRAMA/SAIDA/STL/bmo/05_Botao_triangulo_azul.stl.
- CAIN_Lab: 594a78227e999610ce1a8830fc9a49c4718dac6b; execução de core.js com semente 71, 300 passos a 1/60 s, amostragem a cada 5, 20 corpos e gravidade/vento; teste nativo test_world_physics.js.

## Regressão e estresse (Linux)
120 casos anteriores + 12 casos novos = 132 casos automatizados. Chromium real: 19 bancadas + 15 fluxos adicionais, sem erro JavaScript. 240 requisições HTTP em 8 trabalhadores: 240/240; 2,375 s totais, p95 0,2586 s, pico RSS 42.180 KiB (processo Python Linux). 30 sessões SQLite únicas e memória adaptativa válida. Resultados de execução local, não benchmarks de hardware do usuário.

## Distribuição
Instalador NSIS candidato Windows x64: Python 3.12.10 embutido, wheels Windows x64 (numpy, scipy, trimesh, cv2, Playwright), ícone próprio, launcher e atalho de rollback. Chromium de sistema: Edge/Chrome, ou ARGOS_CHROMIUM. Sem BAT. Instalação lado a lado em %LOCALAPPDATA%/Programs/ARGOS/versions; dados por padrão em %LOCALAPPDATA%/ARGOS. A atualização consiste em executar um novo instalador; valida importações, bancada e manifesto SHA-256 antes de trocar current.ini atomicamente. Rollback valida versão anterior e troca ponteiro; os dados permanecem fora dos slots. Não há download OTA automatico nem assinatura digital. Hashes verificam integridade, não autenticidade. Windows físico/VM e macOS ainda não executados; a lógica de update/rollback foi testada com diretórios temporários no Linux. Não apagar versões manualmente antes de confirmar.
Instalar em Windows: executar o EXE e abrir ARGOS pelo Menu Iniciar; para voltar, fechar ARGOS e executar “ARGOS Rollback”. A primeira instalação não tem versão anterior. Se houver alerta de Windows sobre assinatura/compatibilidade, não ignorar; validar procedência e aguardar homologação local.
Linux: python -m pip install -r requirements-v07.txt; python -m argos.workbench. Requer Python 3.12 e navegador Chromium acessível. Para testes: ARGOS_CHROMIUM=/caminho/chromium python -m unittest discover -s tests -v.

## Pendências da rodada 5
1. Homologar instalação/upgrade/rollback/desinstalação em Windows limpo e testar pacote Linux/macOS conforme disponibilidade.
2. Integrar execução/controle e testes E2E dos jogos; ampliar cobertura XODÓ, validar origami/STL contra relevância dos contatos; obter CINÉTICA e demais alvos reais.
3. Integrar CERBERUS atualizado (0.3.0 disponível), gate completo com PTSA, validar casos reais complexos; assinatura de distribuição e canal OTA.
4. Revisar candidatas sem substituir main; consolidar V1.0 apenas depois de evidências reais.
