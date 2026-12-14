"""Monta assets/ficha.js com o MESMO gerador de ficha técnica em PDF do Banco de Produtos (representante.ilumi.com.br).
Copia do banco.html as funções do PDF, as fontes e o logo, sem alterar o desenho da ficha."""
import re, sys
src = open(sys.argv[1], encoding='utf-8').read()
dst = sys.argv[2]
def func(nome):
    i = src.index('function ' + nome + '(')
    j = src.index('{', i); n = 0; k = j; s = None; esc = False
    while True:
        c = src[k]
        if s:   # dentro de string
            if esc: esc = False
            elif c == '\\': esc = True
            elif c == s: s = None
        elif c in '"\'': s = c
        elif c == '/' and src[k + 1] == '/' and src[k - 1] in ' \n;{}': k = src.index('\n', k); continue
        elif c == '{': n += 1
        elif c == '}':
            n -= 1
            if n == 0: return src[i:k + 1]
        k += 1
def var(nome):
    m = re.search(nome + r'\s*=\s*("(?:[^"\\]|\\.)*")', src); return f'var {nome}={m.group(1)};'
FN = ['isUrl', 'driveId', 'loadJsPDF', 'imgData', 'productPhoto', 'hexRgb', 'pdfTxt', 'loadQR', 'pngData', 'pdfFonts', 'mapLimit', 'boldMarks', 'richLines',
      'drawRich', 'bcDigits', 'bcModules', 'fichaBarras', 'fichaMedidas', 'drawFicha', 'loadPdfFonts', 'certInfo', 'certMeta', 'certExpired', 'lineColor', 'fmtNcm']
out = ['/* ILUMI — ficha técnica em PDF, idêntica à do Banco de Produtos (gerada por ficha/extrai_ficha.py a partir do banco.html). */', '(function(){', "'use strict';",
       var('LOGO_W'), var('FONTS_GZ'), var('FONTS_LEN'), 'var FONT_M5,FONT_M7,FONT_M9;',
       "var nrm=function(s){return String(s==null?'':s).normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().trim()};",
       "var LOGIST=/^(Dimensões com embalagem|Peso líquido|Código de barras|Embalagem de transporte)/i;",
       "var CERT_X=[['num','Nº do certificado'],['rev','Revisão do certificado'],['norma','Norma / Portaria'],['emi','Emissão do certificado'],['val','Validade do certificado'],['dc','Descrição no certificado']];",
       "var TEMA_DEF={destaque:'#149546'};var D=window.ILUMI_FICHA_BASE||{tema:{},linhas:{}};"]
for f in FN:
    try: out.append(func(f))
    except ValueError: print('não achei', f)
out.append(r'''
function salva(name,blob){var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},4000)}
/* registro do cadastro -> produto no formato do Banco */
function produto(r){var p=Object.assign({},r.p),ci=certInfo(r.ce);p.i=r.i||null;p.im=p.i?[p.i].concat(r.mais||[]):[];p.cs=ci.cs;p.ce=ci.ce||null;p.ct=ci.ct||null;p.cm=certMeta(r.ce);p.sp=p.sp||[];return p}
window.ILUMI_FICHA=function(r,btn){
  var p=produto(r),lbl=btn?btn.innerHTML:'';if(btn){btn.disabled=true;var sm=btn.querySelector('small');if(sm)sm.textContent='Gerando PDF…'}
  var fim=function(){if(btn){btn.disabled=false;btn.innerHTML=lbl}};
  return Promise.all([loadJsPDF(),pngData(LOGO_W,4000),loadQR(),loadPdfFonts(),productPhoto(p)]).then(function(x){
    var doc=new x[0]({unit:'mm',format:'a4',compress:true});pdfFonts(doc);drawFicha(doc,p,x[4],x[1],x[2]);
    salva('ficha-tecnica-'+String(p.c).replace(/[^\w-]+/g,'-')+'.pdf',doc.output('blob'));fim()
  }).catch(function(e){fim();alert(e&&e.message||'Não foi possível gerar o PDF.')})};
})();''')
txt = '\n'.join(out)
# bibliotecas servidas pelo próprio site (sem depender de CDN)
R0 = "(document.documentElement.getAttribute('data-root')||'/')"
txt = txt.replace("'https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js'", R0 + "+'assets/vendor/jspdf.umd.min.js'")
txt = txt.replace("'https://cdnjs.cloudflare.com/ajax/libs/qrcode-generator/1.4.4/qrcode.min.js'", R0 + "+'assets/vendor/qrcode.min.js'")
assert 'cdnjs' not in txt
open(dst, 'w', encoding='utf-8').write(txt)
print('ok', len(txt) // 1024, 'KB')
