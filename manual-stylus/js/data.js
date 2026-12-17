/* =========================================================================
   ILUMI STYLUS+ — Conteúdo do manual
   -------------------------------------------------------------------------
   TODO o conteúdo técnico fica neste arquivo. Para incluir as etapas de
   montagem, edite apenas o array `steps` de cada modalidade.

   Regras de fidelidade:
   - Cada etapa traz `fonte`: de onde a informação foi tirada.
   - Etapas com `pendente: true` aparecem como "Em preparação" e NÃO trazem
     instrução de montagem. Substitua-as pelas etapas dos arquivos CorelDRAW
     oficiais (4x2, 4x4 e monobloco na 4x4), na mesma ordem dos arquivos.

   Formato de uma etapa:
   {
     titulo:  'Encaixe o módulo',              // curto e objetivo
     texto:   'Uma ou duas frases simples.',
     img:     'assets/img/arquivo.svg',        // ilustração técnica
     alt:     'Descrição da imagem',
     marcas:  [{ x: 62, y: 40, rotulo: 'Parafuso' }], // destaques em % da imagem
     itens:   ['Lista curta (opcional)'],
     alerta:  true,                            // estilo de segurança (opcional)
     fonte:   'Arquivo 4x2 — página 2'
   }
   ========================================================================= */

const IMG = {
  explodida: 'assets/img/stylus-explodida.svg',
  anel: 'assets/img/anel-nivelador.svg'
};

/* Textos documentados na embalagem STYLUS+ (CDR "ilumi_embalagem stylus ... AGO2026") */
const SEGURANCA = {
  titulo: 'Antes de começar',
  texto: 'Desligue a energia elétrica antes da instalação.',
  itens: [
    'Desligue a energia elétrica antes da instalação.',
    'A instalação deve ser feita por um profissional qualificado, conforme a NBR 5410.',
    'Não utilize o produto se ele estiver visivelmente danificado.'
  ],
  alerta: true,
  fonte: 'Embalagem STYLUS+ (textos Importante, Instalação e Riscos)'
};

/* Componentes como nomeados no visualizador 3D oficial (3d.ilumi.com.br) */
const PECAS = {
  titulo: 'Conheça as peças',
  texto: 'Identifique cada componente antes de montar.',
  img: IMG.explodida,
  alt: 'Vista explodida da STYLUS+: placa à esquerda, módulo com tomada ao centro e anéis niveladores à direita',
  marcas: [
    { x: 22, y: 76, rotulo: 'Placa STYLUS+' },
    { x: 62, y: 60, rotulo: 'Corpo / módulo' },
    { x: 75, y: 79, rotulo: 'Anel nivelador' }
  ],
  itens: ['Placa STYLUS+', 'Parafusos de fixação', 'Corpo (tecla + tomada)', 'Anel nivelador'],
  fonte: 'Ilustração da embalagem + nomes das peças no visualizador 3D oficial'
};

const pendente = (arquivo) => ([
  {
    pendente: true,
    titulo: 'Montagem passo a passo',
    texto: 'As etapas desta modalidade serão inseridas a partir do arquivo técnico oficial.',
    fonte: arquivo
  },
  {
    pendente: true,
    titulo: 'Conferência e resultado final',
    texto: 'A conferência da montagem e o resultado final virão do mesmo arquivo técnico.',
    fonte: arquivo
  }
]);

const MODOS = [
  {
    id: '4x2',
    num: '01',
    titulo: 'Instalação 4x2',
    resumo: 'Instalação da linha STYLUS+ em caixa 4x2.',
    icone: 'cx42',
    steps: [SEGURANCA, PECAS, ...pendente('Arquivo CorelDRAW: Instalação STYLUS+ em caixa 4x2')]
  },
  {
    id: '4x4',
    num: '02',
    titulo: 'Instalação 4x4',
    resumo: 'Instalação da linha STYLUS+ em caixa 4x4.',
    icone: 'cx44',
    steps: [SEGURANCA, PECAS, ...pendente('Arquivo CorelDRAW: Instalação STYLUS+ em caixa 4x4')]
  },
  {
    id: 'monobloco',
    num: '03',
    titulo: 'Conjunto monobloco na 4x4',
    resumo: 'Instalação do conjunto monobloco STYLUS+ em caixa 4x4.',
    icone: 'mono',
    steps: [SEGURANCA, PECAS, ...pendente('Arquivo CorelDRAW: Conjunto monobloco STYLUS+ em caixa 4x4')]
  }
];

/* Visualizador 3D oficial. As vistas são as que o próprio visualizador lista. */
const VIEWER = {
  url: 'https://3d.ilumi.com.br/stylus-mais-lancamento',
  vistas: ['Lançamento Stylus +', 'Placa Stylus +', 'Parafusos de Fixação', 'Corpo Tecla + Tomada', 'Anel Nivelador', 'Kit 4 Anel Nivelador']
};

/* Fotos da linha (pasta STYLUS+ no Google Drive, arquivos com link público).
   Para hospedar no GitHub Pages sem depender do Drive, salve as imagens em
   assets/fotos/ e troque `src` pelo caminho local. */
const FOTOS = [
  ['2113', '1QQ-Oah1IoN1s4dekXReubqVewiBG6v0I'],
  ['21143', '168UaVIGgZh7IwgvhILzVyBmN7V8-6jwM'],
  ['2117 / 2122', '183TzjEDU8d4pZaaRqEBWo6U1aDSpxqTH'],
  ['2118 / 2124', '1Q24O7FI085kRm09y7lFUAXCTYqzBJCeb'],
  ['2119 / 2127', '1-mNnWxynm1O1bv4BXqhAL0_jdFLCWA_e'],
  ['21140 / 21141', '1WCJ7xGwB-24OWPl1mVIrMvdUBn63tyQh'],
  ['21200 / 21201 / 21280 / 21281', '1OJEmpcWpvcJ-0_TD2lFzzQ7iUsvUWm5T'],
  ['21210 / 21211', '146ixpZuN7X2ECzNoaCpHmdtTyC7PLADu'],
  ['211200 / 211210', '1OowjqqZy7nnkCJaqGhek928rE_NQEQah'],
  ['211201 / 211211', '10rYqOSBqofIFd_gzeA7MOU9LizcuTq58']
].map(([ref, id]) => ({ ref, src: `https://lh3.googleusercontent.com/d/${id}=w600` }));
