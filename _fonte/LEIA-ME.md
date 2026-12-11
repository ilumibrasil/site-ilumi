# Gerador do site ILUMI

Gera as ~968 páginas estáticas a partir do export do Banco de Produtos.

## Como gerar
1. Coloque o export do Banco em `_fonte/dados/data.raw` (essa pasta NÃO vai para o Git: o export contém usuários).
   Ou aponte outro caminho: `ILUMI_DADOS=/caminho/data.raw`.
2. Rode, com Python 3.11 ou mais novo:
   - Domínio final (www.ilumi.com.br): `python3 _fonte/gen.py`
   - Prévia no GitHub Pages: `ILUMI_BASE=/site-ilumi/ python3 _fonte/gen.py`
3. O resultado sai em `_fonte/saida/` (ou em `ILUMI_SAIDA`). Copie o conteúdo para a raiz do servidor.

## Onde mudar o quê
- Telefone, ordem das categorias e linhas, mais vendidos, banners e frases das linhas: topo do `gen.py`.
- Cards, listas e página de produto: `v3.py`.
- WhatsApp e newsletter sem gerar de novo: `assets/config.js` no servidor.
- Estilos e comportamento: `assets/site.css` e `assets/site.js`.
- Fotos com transparência (corrigidas do fundo preto do Drive): `assets/fotos/<id-do-drive>.webp`.
