# ARGOS v0.4 — Investigador e Testador de Mundos Virtuais
Desenvolvimento privado. Nada publicado no GitHub. Versões anteriores preservadas nos pacotes originais.

## Executar
Python 3.10+; `python -m pip install -r requirements-v03.txt`; `python -m playwright install chromium` (download inicial). Execute `python -m argos.workbench` ou `iniciar_ARGOS_v04.bat`. O navegador abre um servidor local 127.0.0.1; Ctrl+C encerra. ARGOS_DATA define pasta de dados; ARGOS_CHROMIUM define binário Chromium. O instalador Windows anterior é apenas legado e não deve ser usado para distribuir a v0.4.

## Novidades
- 14ª bancada: auditoria espacial contínua por distância euclidiana mínima entre segmento XYZ e sólido AABB, para esfera de raio conhecido.
- Importação de trajetória JSON, importação de malha triangular indexada JSON, exportação de laudos com hash, visualização XY.
- Exemplos saudáveis e defeituosos em `examples/trajectory_*.json` e `examples/mesh_*.json`.
- 49 testes unitários, incluindo 500 segmentos pseudoaleatórios de semente 42; 14 abas capturadas e verificadas via harness Chromium conectado ao servidor real.
- Evidências: `evidence/v04/`, galeria offline `galeria_v04.html`; documentação `docs/EVOLUCAO_V04.md`.

## Limites
Não simula forças nem valida malhas arbitrárias contra autointerseção. Trajetórias assumem segmentos lineares entre amostras, esfera e caixas estáticas; a medida de sobreposição radial não é profundidade mínima de translação física. A vista XY é uma projeção, não um render 3D. Malhas usam topologia indexada sem soldagem automática. Aprovação refere-se exclusivamente às verificações selecionadas. MuJoCo, Hypothesis, FCL, iv4XR e integração com os jogos reais seguem pendentes. A tentativa de instalação conjunta falhou na resolução de Hypothesis; nenhuma dessas três dependências foi instalada nesta rodada. Sem instalador Windows compilado ou testado; PTSA integral pendente. A captura usa HTML/CSS/JS real e transporte de teste local, não homologação de navegação nativa. A interface anterior continua disponível.

Testes: `python -m unittest discover -s tests -v`. Capturas: `python -m tests.capture_v04` ou `PYTHONPATH=. python tests/capture_v04.py` em Linux com Chromium em /usr/bin/chromium.
