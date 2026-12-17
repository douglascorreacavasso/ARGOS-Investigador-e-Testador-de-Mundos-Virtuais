# Plano de desenvolvimento, validação e distribuição

## Rodadas e gates

| Fase | Entrega | Critério de passagem |
|---|---|---|
| 0 — Base anterior | v0.1, 2D aleatório | 11 testes legados preservados |
| 1 — Motor local | v0.2 grade 2D/3D, oráculos, evidências e interface | testes, cenários saudáveis e defeitos, replay, limites e tela real |
| 2 — Contratos reais | Adaptador de PLAYER ou Studio Games, e MYSITE local | 1 alvo 3D e 1 web real com build/seed e relatório; regressão reproduzível |
| 3 — Pesquisa de agentes | iv4XR/aplib + Hypothesis, estratégias independentes | benchmark mesmos seeds/orçamentos, recall de defeitos injetados, falsos positivos, tempo e cobertura |
| 4 — Geometria/física | BVH, triângulos, CCD, navmesh, referência MuJoCo/CINÉTICA | cenas sintéticas e reais, contatos legítimos, interpenetrações, estabilidade sob passo variável |
| 5 — Visual/comportamento | OpenCV regiões, OTA/ÍRIS, animação, NPCs, interface desktop | dataset rotulado com negativos, variação de escala e iluminação, máscaras e evidência temporal |
| 6 — Aprendizado | ML-Agents ou alternativa apropriada, memória MNEMOS | superar baselines em conjunto de validação separado; medir transferência e esquecimento |
| 7 — Produção | executável e instalador, atualização/rollback, suporte ao Windows | instalação limpa e upgrade, ícone correto, testes em Windows e recuperação de dados |
| 8 — Homologação | campanhas nos projetos beneficiados, CERBERUS e PTSA | gates independentes; documentação, logs, evidências e rastreabilidade |

Não há autorização para criar ou publicar repositório. Fases 2–8 são planejamento, não execução concluída. O protocolo universal integral não foi fornecido nesta conversa; estrutura de evidências, rollback e testes é preparada, mas não se declara conformidade PTSA integral.

## Critérios mensuráveis para futuras campanhas

- Exatidão: recall e precisão por categoria em dataset com defeitos conhecidos, saudável e casos ambíguos; não usar a taxa dos defeitos artificiais como taxa de produção.
- Cobertura: espaço alcançável, transições, regras e eventos; exigir denominador conhecido ou identificar cobertura como estimada. Escopo fixado antes da comparação.
- Estabilidade: taxa de replay em múltiplas sementes e versões, inconclusivos e flakiness separados; armazenar configuração de passo temporal, relógio e estado inicial.
- Recursos: tempo p50/p95 por ação e campanha, RAM/VRAM, disco, número de resets; orçamento de replay separado e deadline global futuro. Em máquina 32 GB RAM e GPU 12 GB, proposta inicial CPU e 4 workers; treinamento GPU opcional após medir consumo.
- Física: tolerância explícita, unidades e lista de contatos permitidos, condições de fronteira e validação por simulador independente.
- UI: verificar cliques, foco, teclado, escalas, viewports, navegação, restauração, mensagem de erro e exportação. Para mobile real, não confundir viewport emulado com aparelho físico.
- Aprendizado: treino/validação/teste separados, comparação com BFS/aleatório, avaliação por versão e rollback do modelo.

## Evidência desta versão

27 testes unittest aprovados (11 legados, 16 novos), 100 sementes no teste aleatório v0.2, sete defeitos injetados detectados/reproduzidos, 19 células alcançáveis e 114 pares estado-ação no mundo saudável, cobertura integral com 450 ações primárias. Agentes 4 com 1000 ações e detecção de parede; 4 testes Chromium (duas páginas x dois viewports), 2 positivos e 2 negativos esperados; OpenCV detectou exatamente 8% de pixels alterados em imagem controlada. Interface Tkinter executada em display virtual Linux e capturada após campanha. Ver arquivos de evidência.

## Limitações abertas

- A grade 3D é discreta; não há renderização ou física 3D contínua. AABB é triagem e pode indicar falsos positivos. Não há detecção comprovada de autointerseção de malha.
- A exploração sistemática conhece mapa e usa resets repetidos; não representa exploração livre de mundo desconhecido. Ações de replay/minimização são adicionais ao orçamento informado. Redução é heurística limitada e não garante mínimo global.
- Apenas regras de referência específicas; para alvos com pontuação negativa, teleporte válido, saúde diferente ou geometria dinâmica adaptar oráculos. Falhas de reset e erros externos podem interromper a campanha sem relatório final.
- HTTP exemplo local, sem autenticação e sessão multiusuário. Não abrir porta externa. Chromium testado com HTML autocontido via set_content; navegação file:// foi bloqueada pela política do ambiente. Assets externos e sites reais não foram testados.
- Comparação visual exige mesma dimensão/alinhamento; não detecta significado semântico. Plugins iv4XR/Hypothesis/ML-Agents não integrados; Hypothesis não estava instalado. O comparador OpenCV e Playwright são extensões opcionais testadas via CLI/API; não expostos na GUI atual.
- Não há teste Windows, EXE/MSI compilado, atualização automática, assinatura digital, instalador testado, sandbox forte, treinamento de IA, publicação ou integração com repositórios reais.
- Ainda faltam testes de interface completos, grandes mundos, tempos-limite globais, telemetria, render 3D, plugins nativos, dados de benchmark de produção e revisão de licenças de dependências para distribuição.
