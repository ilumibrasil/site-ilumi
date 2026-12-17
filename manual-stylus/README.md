# Manual de instalação ILUMI STYLUS+

Aplicação web estática (HTML, CSS e JavaScript puros), pronta para GitHub Pages.

## Estrutura

```
index.html                 telas: início, tutorial, 3D, anel nivelador
css/style.css              visual (paleta do site ILUMI, mobile-first)
js/data.js                 TODO o conteúdo técnico (etapas, peças, fotos)
js/app.js                  navegação, progresso, ampliação, tela cheia, 3D
assets/img/*.svg           desenhos vetoriais extraídos do CDR da embalagem
fonts/ (opcional)          Gotham-Black.woff2 e Gotham-Book.woff2
```

## Publicar no GitHub Pages

1. Envie esta pasta para um repositório.
2. Settings → Pages → Deploy from a branch → `main` / raiz.

## Navegação (links diretos)

`#inicio` · `#4x2` · `#4x4` · `#monobloco` · `#4x2-3` (etapa 3 da 4x2) · `#tresd` · `#anel`

O link `#4x2-3` permite mandar uma etapa específica por WhatsApp.

## Como incluir as etapas dos arquivos CorelDRAW

Edite apenas `js/data.js`. Em cada modalidade, troque as etapas `pendente`
pelas etapas reais, na mesma ordem do arquivo oficial. Cada etapa aceita
`titulo`, `texto`, `img`, `alt`, `marcas` (destaques em % da imagem),
`itens` e `fonte`.

Para extrair os desenhos do .cdr: exporte cada etapa como SVG no CorelDRAW
(Arquivo → Exportar → SVG, texto convertido em curvas) e salve em `assets/img/`.

## Fontes

Gotham é uma fonte licenciada. Coloque os arquivos `.woff2` em `fonts/`
(nomes acima) e o site passa a usá-la. Sem eles, usa Montserrat.

## Visualizador 3D

O visualizador oficial (`3d.ilumi.com.br/stylus-mais-lancamento`) aceita
incorporação por iframe. Ele só carrega quando o usuário toca em
"Carregar visualizador 3D" (economiza dados no celular). Sempre há também
o botão "Abrir em nova aba".

## Fotos

As fotos da linha vêm da pasta STYLUS+ do Google Drive (links públicos).
Para não depender do Drive, salve versões leves (.webp, ~600 px) em
`assets/fotos/` e ajuste `FOTOS` em `js/data.js`.
