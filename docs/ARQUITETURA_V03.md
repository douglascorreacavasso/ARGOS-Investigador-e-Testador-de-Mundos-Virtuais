# ARGOS v0.3 — arquitetura da bancada local

Objetivo: um programa único para investigar mundos virtuais, e não um conjunto de interfaces de terceiros. Núcleo Python preservado da v0.2; nova interface HTML/CSS/JS local inspirada nos padrões de Playwright UI Mode/Trace Viewer, Allure e AltTester. O servidor escuta somente 127.0.0.1; navegador local como interface nesta etapa. Sem login, cloud, GitHub, telemetria remota ou IA generativa obrigatória.

## Camadas
- Interface: 13 bancadas, menu permanente, indicadores, visualizações, comandos, relatórios, ajuda.
- Orquestração: campanhas, orçamento, sementes, catálogo de capacidades, persistência, replay e regressão. No protótipo execução por solicitação; ainda não há fila durável, pausa/cancelamento de campanhas ou isolamento de workers.
- Observação/controle: contrato World/Adapter para grades; ponte HTTP local v0.2 pela CLI; exemplos web offline. Próximos: Java, Godot, Unity, Unreal, física e alvos desktop.
- Oráculos: posição, transições, pontuação, saúde, acessibilidade, AABB, topologia, comparação pixel, trajetória analítica, HTML e metamorfismo X.
- Memória/evidência: SQLite, JSON e hash, replay e redução, histórico e gate comparável. Futuro: incidentes por ocorrência, imagens/trace por sessão e relatórios Allure.

## 13 abas
| Aba | Funcionalidade atual | Próxima etapa |
|---|---|---|
| Central | mapa isométrico discreto, KPIs e achados reais da demo | seleção de projetos, sessões e status de workers |
| Mundos | mapa JSON, camadas, seed, estratégia, orçamento | navmesh, render e adaptadores |
| Geometria | importar AABB; topologia de malha Trimesh de referência | OBJ/GLB, FCL e viewport 3D |
| Física | teste analítico de queda livre sintética | MuJoCo/Bullet, contato e articulação |
| Visão | OpenCV em imagens locais de referência | importação de pares, máscaras e perceptual |
| Interfaces | Playwright em exemplos locais desktop/mobile | alvos instrumentados e traces por execução |
| Regras | invariantes e espelhamento X | Hypothesis e contratos customizáveis |
| Agentes | campanhas de 1–16 agentes; até 4 threads | workers, checkpoints, RL e estresse progressivo |
| Reprodução | sequência mínima e estado antes/depois | vídeo e replay de mundo real |
| Memória | SQLite e comparação da sessão com baseline | seleção de qualquer sessão e migrações |
| Evidências | exportação JSON e resumo | pacotes ZIP por campanha e Allure |
| Integrações | catálogo de motores com estado declarado | instalação, capacidade e health check |
| Aula | orientação, ícone e paleta | tutoriais interativos e preferências |

## Identidade
Ícone do ARGOS preservado (olho e sensores). Cores: #0A1220 fundo, #111F30 painel, #172A3E vidro, #F5BD64 âmbar de investigação, #69D6E7 ciano de interação, #66DBAB verde validado, #FF818E vermelho de falha. Tipografia Segoe UI/Arial. Cores sempre acompanhadas de texto. Layout responsivo básico, revisão mobile ainda pendente.

## Integrações do ecossistema (planejadas)
PLAYER/Studio Games: navmesh, colisões, regras e desempenho; XODÓ: corpos e juntas; CAIN: mundos e comportamento; MYSITE: UI desktop/mobile; ORIGAMI: autointerseção; OTA/OCROTA/VOTRA/ÍRIS: percepção; MRC/MNEMOS: memória de padrões; GÊNESIS/ONÍRIA: cenários e previsão; CERBERUS/PTSA: validação independente. Nenhum conectado nesta rodada.

## Limitações e próximos gates
Demonstração 2D/3D discreta, não física 3D. AABB é candidato, topologia não prova ausência de interseções. Visão e interface usam alvos de referência. Capturas da aplicação renderizada no Chromium via harness local: política bloqueia navegação URL direta; o harness injeta HTML/CSS/JS originais e encaminha requisições por Python ao servidor HTTP real. Exportação verificada pelo conteúdo do Blob, não pelo salvamento nativo do navegador. Testes unitários executados no Linux, não Windows. A v0.2 Tk permanece disponível para rollback. Instalador Windows não compilado. Protocolo Universal/PTSA completo ainda pendente de execução e homologação.
