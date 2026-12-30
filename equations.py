"""Constrained math fragments only. Never compile an OCR document as TeX."""
import os, re, subprocess, tempfile
from functools import lru_cache
import fitz

COMMANDS=set("""
frac dfrac tfrac binom dbinom tbinom sqrt left right big Big bigg Bigg bigl bigr Bigl Bigr
alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi pi varpi rho varrho sigma varsigma tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega
infty partial nabla pm mp times div cdot cdots ldots dots vdots ddots ast star circ bullet angle triangle perp parallel sim approx simeq equiv neq ne ge le geq leq ll gg propto cong
sin cos tan cot arcsin arccos arctan sec csc sinh cosh tanh coth log ln exp lim limsup liminf max min sup inf det gcd arg mod pmod bmod
sum prod coprod int iint iiint oint limits nolimits bigcup bigcap cap cup forall exists nexists in notin subset subseteq supset supseteq emptyset varnothing setminus neg land lor wedge vee oplus otimes
rightarrow leftarrow to mapsto Rightarrow Leftarrow Leftrightarrow leftrightarrow longrightarrow Longrightarrow implies iff gets uparrow downarrow
vec bar overline underline hat widehat tilde widetilde dot ddot prime overrightarrow overbrace underbrace overset underset
text textrm mathrm mathbf mathit mathsf mathcal mathbb mathfrak operatorname displaystyle textstyle quad qquad lvert rvert vert Vert lVert rVert langle rangle lbrace rbrace backslash degree
""".split())
ENV=r'(?:p?matrix|bmatrix|vmatrix|Vmatrix|Bmatrix|cases|aligned|gathered|smallmatrix)'
MATH=re.compile(r'\$\$.*?\$\$|\$(?:[^$\n]+)\$',re.S)
TRANSLATE={'−':'-','×':r'\times ','÷':r'\div ','·':r'\cdot ','∞':r'\infty ','≤':r'\le ','≥':r'\ge ','≠':r'\ne ','→':r'\to ','∫':r'\int ','∑':r'\sum ','±':r'\pm ','≈':r'\approx ','π':r'\pi ','α':r'\alpha ','β':r'\beta ','θ':r'\theta ','Δ':r'\Delta '}
for symbol,command in zip('γδεζηικλμνξρστυφχψωΓΘΛΞΠΣΥΦΨΩ',
    'gamma delta epsilon zeta eta iota kappa lambda mu nu xi rho sigma tau upsilon phi chi psi omega Gamma Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega'.split()):
    TRANSLATE[symbol]='\\'+command+' '
def normalize(text):
    text=re.sub(r'(?m)^\s*(\\begin\{('+ENV+r')\}.*?\\end\{\2\})[ \t]*$',lambda m:'$$'+m[1]+'$$',text,flags=re.S)
    text=text.replace(r'\[','$$').replace(r'\]','$$').replace(r'\(','$').replace(r'\)','$')
    text=re.sub(r'\$\$(.*?)\$\$',lambda m:'$$'+' '.join(m[1].splitlines())+'$$',text,flags=re.S)
    text=re.sub(r'(?<!\$)\$([^$]+)\$(?!\$)',lambda m:'$'+' '.join(m[1].splitlines())+'$',text)
    # Detect unmarked formula lines, including common OCR superscripts.
    def plain(piece):
        # Use a flat character class to keep the scanner linear.
        pattern=r'[A-Za-z0-9α-ωΑ-Ω()+*/^_=.,{}⁰¹²³⁴⁵⁶⁷⁸⁹√∞≤≥≠−×÷±→∑∫≈<>\[\]\\ \t-]+'
        def wrap(m):
            value=m[0].strip(' \t.,')
            if not value or not re.search(r'\\[A-Za-z]+|[=^_⁰¹²³⁴⁵⁶⁷⁸⁹√∑∫≤≥≠±≈]|\d\s*[+*/-]\s*\d|[A-Za-z]\s*[+*/-]\s*[A-Za-z0-9]',value):
                return m[0]
            if not re.search(r'[a-zA-Z0-9α-ω]',value): return m[0]
            return m[0].replace(value,'$'+value+'$',1)
        return re.sub(pattern,wrap,piece)
    return ''.join(part if i%2 else plain(part) for i,part in enumerate(re.split('('+MATH.pattern+')',text,flags=re.S)))

class Invalid(ValueError): pass

def sanitize(expr):
    expr=re.sub('[⁰¹²³⁴⁵⁶⁷⁸⁹]+',lambda m:'^{'+m[0].translate(str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹','0123456789'))+'}',expr)
    x=expr.translate(str.maketrans(TRANSLATE)).replace('²','^{2}').replace('³','^{3}').replace('°',r'^{\circ}')
    x=re.sub(r'√\(([^()]*)\)',r'\\sqrt{\1}',x)
    x=re.sub(r'√([\w]+)',r'\\sqrt{\1}',x)
    x=x.replace(r'\degree',r'^{\circ}')
    if not x or len(x)>1000 or '^^' in x or re.search(r'[^ -~]|[#~%$]',x): raise Invalid(expr)
    rest=re.sub(r'\\(?:begin|end)\{'+ENV+r'\}', '',x)
    for cmd in re.findall(r'\\([a-zA-Z]+|.)',rest):
        if cmd not in COMMANDS and cmd not in ('\\','{','}',',',';',':','!',' ','|','_'): raise Invalid(expr)
    return x

@lru_cache(maxsize=180)
def typeset(expr,display):
    x=sanitize(expr)
    code=r"""\documentclass[12pt]{article}
\usepackage{amsmath,amssymb}
\pdfmapfile{+cm.map}\pdfmapfile{+symbols.map}
\pagestyle{empty}
\begin{document}
\setbox0=\hbox{$""" + (r'\displaystyle ' if display else '')+x+r"""$}
\pdfpagewidth=\dimexpr\wd0+4pt\relax
\pdfpageheight=\dimexpr\ht0+\dp0+4pt\relax
\pdfhorigin=2pt\pdfvorigin=2pt
\shipout\box0
\end{document}"""
    with tempfile.TemporaryDirectory() as tmp:
        with open(tmp+'/formula.tex','w') as f: f.write(code)
        env={k:os.environ[k] for k in ('PATH','TEXMF','TEXFORMATS') if k in os.environ}
        env.update(HOME=tmp,openin_any='p',openout_any='p',shell_escape='f')
        try:
            subprocess.run(['pdflatex','-no-shell-escape','-halt-on-error','-interaction=batchmode','formula.tex'],cwd=tmp,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=5,check=True)
            with fitz.open(tmp+'/formula.pdf') as doc:
                page=doc[0]
                w,h=page.rect.width,page.rect.height
                if len(doc)!=1 or w>1150 or h>450 or min(w,h)<4: raise Invalid(expr)
                return page.get_pixmap(matrix=fitz.Matrix(4,4)).tobytes('png'),w,h
        except (subprocess.SubprocessError,OSError,RuntimeError,ValueError) as err:
            raise Invalid(expr) from err
