# Redesign premium — ponto de parada (11/12/2026 15:09)
Feito: gen.py (dados + facetas amp/volt/cor), paginas.py (todos os templates novos), assets/site.css (reescrito), favicon.
Falta: reescrever assets/site.js para a marcação nova (busca com sugestões [data-sugere], motor de filtros #catalogo/catalogo.json,
comparador (localStorage, #cmp-bar, /comparar/ com fichas.json), galeria/zoom (#zoom, #fotos-pp), compartilhar, pp-nav scrollspy,
menu móvel/dropdowns (.has-dd.aberto, --nav-top, --hdr-h), hero slideshow (.hs/.hs-dot/.hs-pausa), timeline (.tl-i.on), calculadora
de tomadas (#calc-t), filtro de documentos (#dc-q), reveal (.rv.in), img .ok; manter blocos de representantes, 3D, painéis, newsletter, amperagem).
Depois: testar 390/768/1280, checar links, ILUMI_BASE=/site-ilumi/ python3 gen.py, copiar saida e _fonte para /home/claude/site-ilumi, push.
Versão publicada atual: commit 50c6897 (intacta). Backups: /tmp/gen.v6.bak, /tmp/v3.v6.bak.
- 3D nativo: assets/3d (model-viewer + meshopt). Portar carregarGLB() do _fonte/assets/site.js do repo para o novo site.js.
- Página Linhas (versão no ar) tem explorar.py (seletor + monobloco por rolagem). Levar para o redesign.
- Ícones: usar _fonte/icones.json (Lucide + Simple Icons) também no redesign (substituir ico/ico2/icone).
