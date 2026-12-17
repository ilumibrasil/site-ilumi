# Site ILUMI: como gerar, atualizar e publicar

Site estático (HTML pronto, sem banco de dados nem servidor de aplicação), gerado a partir do **Banco de Produtos ILUMI**.
Rápido, seguro e fácil de hospedar em qualquer lugar (GitHub Pages, Cloudflare Pages, Netlify, hospedagem comum).

## 1. Gerar o site

Requisitos: Python 3.10+. Opcional: `esbuild` (compacta CSS/JS; sem ele o site sai igual, só sem compactar).

```bash
# site final (domínio www.ilumi.com.br)
ILUMI_BASE=/ ILUMI_DADOS=caminho/para/data.raw ILUMI_SAIDA=saida python3 gen.py

# prévia (ex.: GitHub Pages em /site-ilumi/novo/, com noindex)
ILUMI_BASE=/site-ilumi/novo/ ILUMI_PREVIA=1 ILUMI_SAIDA=/tmp/novo python3 gen.py
```

| Variável | Para que serve | Padrão |
|---|---|---|
| `ILUMI_BASE` | caminho do site no servidor | `/` |
| `ILUMI_DADOS` | export do Banco de Produtos (JSON) | `dados/data.raw` |
| `ILUMI_SAIDA` | pasta onde o site é gerado | `saida/` |
| `ILUMI_PREVIA` | `1` = páginas com `noindex` (não aparecem no Google) | desligado |
| `ILUMI_MINIFICA` | `0` = não compactar CSS/JS | `1` |

**Segurança:** o export do Banco tem a lista de usuários (`usuarios`). Ele **nunca** deve ir para um repositório público.
O gerador só usa produtos, imagens, certificados e linhas; os usuários não aparecem no site.

## 2. O que acontece sozinho a cada geração

- **Produtos novos** do Banco ganham página, ficha técnica em PDF e entram na categoria, na linha e no sitemap.
- **Lançamentos** (home): os últimos códigos que entraram no Banco. O arquivo `lancamentos.json` guarda quando cada código apareceu pela primeira vez; **mantenha-o junto do gerador**.
- **Destaques** (home): conjuntos das linhas de embutir, misturados a cada visita.
- **Números** (produtos, certificados INMETRO, representantes, estados) são sempre contados na hora.
- **Redirecionamentos 301** de todos os endereços do site antigo (WordPress): páginas de redirecionamento + arquivo `_redirects`.

## 3. Onde mudar cada coisa

| O quê | Arquivo |
|---|---|
| Representantes (nome, região, UF, telefone, e-mail, canal) | `reps.py` |
| Linha do tempo, cultura (propósito, estratégia, competências), prêmios | `paginas.py` (`HISTORIA`, `secao_cultura`, `PREMIOS_NOVOS`) |
| Páginas institucionais, blog, formulários, política da qualidade, ESG | `institucional.py` |
| Telefones, redes sociais, catálogo PDF, linhas e cores | topo do `gen.py` |
| WhatsApp, e-mails dos formulários, Google Tag, RD Station | `saida/assets/config.js` (pode trocar sem gerar o site de novo) |
| Visual (cores, espaçamentos, componentes) | `assets/site.css` (variáveis em `:root`) |
| Interações (menu, busca, filtros, comparador, formulários, cookies) | `assets/site.js` |
| Explorador 3D do monobloco | `explorar.py` |
| Ícones | `icones.json` (Lucide + Simple Icons) |

## 4. Imagens e 3D

- **Banners das linhas** (`assets/linhas/`): `linha-*.jpg` (2880 px), `linha-*-1440.jpg` (telas comuns) e `painel-*.jpg` (recorte centrado na peça, usado no celular e nas faixas da home).
  Os PSDs em camadas estão na pasta do Marketing: `FOTOS DE PRODUTOS/_BANNERS SITE/parede-falsa/parede-verde/`.
- **Fotos de produtos** vêm do Google Drive pelo Banco de Produtos (link de cada código).
- **Modelos 3D** (`assets/3d/*.glb`): exportar a peça com as partes separadas (placa, tampa, suporte, parafuso, monobloco)
  e montar as animações com `ferramentas/montar_glb.py` (se a peça vier numa malha só, separe antes por material com `ferramentas/separar_pecas.py`); depois compactar com `gltfpack -cc -kn -km`.
- **Fonte**: Open Sans (licença OFL) hospedada no próprio site (`assets/fontes/`), sem chamada ao Google.

## 5. Publicar

1. Gerar com `ILUMI_BASE=/`.
2. Subir o conteúdo de `saida/` para a hospedagem.
3. **Recomendado: Cloudflare Pages.** Ele lê o arquivo `_redirects` e faz 301 de verdade dos endereços antigos, o que preserva o ranqueamento no Google.
   **Hospedagem Apache/cPanel:** use o `.htaccess` gerado junto (mesmos 301, mais https + www e cache). Atenção: é arquivo oculto, confira que ele subiu.
   Outro servidor (nginx, IIS): converter o `_redirects` (uma linha por endereço: `antigo novo 301`).
4. No Google Search Console: enviar `https://www.ilumi.com.br/sitemap.xml`.
5. O guia completo da troca (DNS, testes, Search Console e plano de volta) está em `GUIA-DA-TROCA.pdf`, enviado junto.

## 6. Checklist rápido depois de gerar

- Abrir a home, uma linha, um produto (botão "Ficha técnica"), a busca e o Fale conosco, no computador e no celular.
- Formulários: preencher os e-mails em `config.js` (sem e-mail, o formulário mostra "em configuração" e o telefone).
