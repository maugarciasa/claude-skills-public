#!/usr/bin/env python3
"""CARROSSEL PRO: transforma um roteiro.json em lâminas animadas (HyperFrames) e entrega MP4/PNG prontos pro Instagram.

Uso:
  python3 carrossel.py novo    <pasta> [--estilo editorial]  cria a pasta com um roteiro de exemplo
  python3 carrossel.py montar  <pasta>                       gera laminas/sNN/ (um projeto HyperFrames por lâmina)
  python3 carrossel.py previa  <pasta> [sNN ...]             confere cada lâmina e monta previa.jpg (foto do fim de cada uma)
  python3 carrossel.py render  <pasta> [sNN ...]             renderiza e entrega em <pasta>/entrega/
  python3 carrossel.py tudo    <pasta>                       montar + previa + render
  python3 carrossel.py estilos                               lista os estilos

Marcação no texto: *palavra* = destaque do estilo, ~palavra~ = riscado, **palavra** = negrito, \\n = quebra de linha.
"""
import html, json, math, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

MOTOR = Path(__file__).resolve().parent
ESTILOS = MOTOR / "estilos"
HF = os.environ.get("CARROSSEL_HF", "hyperframes@0.8.186")
# os sons vêm dentro da skill (motor/efeitos); sem eles, usa os do EDIT IA PRO
EFEITOS = Path(os.environ.get("CARROSSEL_EFEITOS", MOTOR / "efeitos" if (MOTOR / "efeitos" / "efeitos.json").exists()
                              else Path.home() / ".editor-video" / "efeitos"))
FORMATOS = {"3:4": 1440, "4:5": 1350}
LARGURA = 1080
EXT_VIDEO = {".mp4", ".mov", ".m4v", ".webm"}

SELO = ('<svg class="selo" viewBox="0 0 40 40"><path fill="#0095F6" fill-rule="evenodd" d="M19.998 3.094 14.638 0l-2.972 5.15H5.432v6.354L0 '
        '14.64 3.094 20 0 25.359l5.432 3.137v5.905h5.975L14.638 40l5.36-3.094L25.358 40l3.232-5.6h6.162v-6.01L40 25.359 36.905 20 40 '
        '14.641l-5.248-3.03v-6.46h-6.419L25.358 0l-5.36 3.094Zm7.415 11.225 2.254 2.287-11.43 11.5-6.835-6.93 2.244-2.258 4.587 4.581 '
        '9.18-9.18Z"/></svg>')
SETA = ('<svg class="seta" viewBox="0 0 34 30" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" '
        'stroke-linejoin="round"><path d="M3 15h27M19 4l11 11-11 11"/></svg>')
CHECK = ('<svg class="ck" viewBox="0 0 32 32"><circle class="ck-c" cx="16" cy="16" r="15"/>'
         '<path class="ck-p" pathLength="1" d="M9 16.5l4.6 4.6L23.5 11"/></svg>')
XIS = ('<svg class="ck" viewBox="0 0 32 32"><path fill="none" stroke="currentColor" stroke-width="3.6" '
       'stroke-linecap="round" d="M9 9l14 14M23 9 9 23"/></svg>')
ENVIAR = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" '
          'stroke-linejoin="round"><path d="M12 19V5M5.5 11.5 12 5l6.5 6.5"/></svg>')
CLIPE = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
         '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/></svg>')
AVIAO = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
         '<path d="M22 2 11 13"/><path d="M22 2 15 22l-4-9-9-4z"/></svg>')


def falha(msg):
    print("ERRO:", msg)
    sys.exit(1)


def ferramenta(nome):
    """Acha ffmpeg/ffprobe/npx no PATH ou nas pastas que o EDIT IA PRO instala."""
    achado = shutil.which(nome)
    if achado:
        return achado
    for pasta in (Path.home() / ".editor-video" / "bin", Path.home() / ".editor-video" / "node" / "bin"):
        for ext in ("", ".exe", ".cmd"):
            p = pasta / (nome + ext)
            if p.exists():
                return str(p)
    falha(f"não achei o {nome}. Rode de novo o instalador do CARROSSEL PRO (ele baixa o {nome} sem senha).")


def roda(cmd, timeout=None, **kw):
    if Path(str(cmd[0])).name.startswith("ffmpeg") and "-nostdin" not in cmd:
        cmd = [cmd[0], "-nostdin", *cmd[1:]]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=timeout, **kw)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 124, "", f"passou de {timeout} s")


# ---------------------------------------------------------------- texto

def esc(s):
    return html.escape(str(s), quote=False)


def limpo(s):
    return re.sub(r"[*~]", "", s)


class Ctx:
    def __init__(self):
        self.n_dest = 0
        self.n_risc = 0


def palavras_marcadas(txt, cls_w, cls_bg, cls_t):
    return " ".join(f'<span class="{cls_w}"><i class="{cls_bg}"></i><span class="{cls_t}" data-layout-allow-occlusion>{esc(w)}</span></span>'
                    for w in txt.split(" ") if w)


def n_pal(s):
    """Palavras em destaque (*...*) do texto: cada uma é um .db que a marca varre com 0,22 s de intervalo."""
    return sum(len(m.split()) for m in re.findall(r"(?<!\*)\*(?!\*)([^*]+?)\*(?!\*)", s or ""))


def inline(s, ctx):
    out, pos = [], 0
    for m in re.finditer(r"\*\*(.+?)\*\*|\*(.+?)\*|~(.+?)~", s):
        out.append(esc(s[pos:m.start()]))
        if m.group(1):
            out.append(f"<b>{esc(m.group(1))}</b>")
        elif m.group(2):
            ctx.n_dest += 1
            out.append('<span class="dest">' + palavras_marcadas(m.group(2), "dw", "db", "dt") + "</span>")
        else:
            ctx.n_risc += 1
            out.append('<span class="risc">' + palavras_marcadas(m.group(3), "rw", "rl", "rt") + "</span>")
        pos = m.end()
    out.append(esc(s[pos:]))
    return "".join(out).replace("\n", "<br>")


def linhas(s, ctx):
    return "".join(f'<span class="ln">{inline(l, ctx)}</span>' for l in str(s).split("\n"))


def paragrafos(s, ctx):
    return "".join(f'<p class="p">{inline(p, ctx).replace(chr(10), "<br>")}</p>' for p in str(s).split("\n\n") if p.strip())


def letras(s, ident=""):
    """Texto que vai ser digitado: a camada fantasma segura o tamanho, a viva mostra as letras e o cursor."""
    vivas = "".join("<br>" if c == "\n" else f'<i class="ch">{esc(c)}</i>' for c in str(s))
    fantasma = esc(s).replace("\n", "<br>")
    return (f'<span class="dig"{ident}><span class="dig-fantasma">{fantasma}</span>'
            f'<span class="dig-vivo">{vivas}<span class="cur"></span></span></span>')


def tamanho(texto, base, minimo, maximo_linhas, fator, largura):
    for t in range(base, minimo - 1, -2):
        n = sum(max(1, math.ceil(len(limpo(l)) * fator * t / largura)) for l in str(texto).split("\n"))
        if n <= maximo_linhas:
            return t
    return minimo


def numero(s):
    """'2.400' -> (2400, 0); '1,5' -> (1.5, 1); '0:50' não é número (devolve None)."""
    s = str(s).strip()
    if not re.fullmatch(r"[\d.]+(,\d+)?", s):
        return None
    inteiro, _, dec = s.partition(",")
    v = float(inteiro.replace(".", "") + ("." + dec if dec else ""))
    return v, len(dec)


# ---------------------------------------------------------------- lâmina

class Lamina:
    def __init__(self, car, i, dados):
        self.car, self.i, self.d = car, i, dados
        self.sid = f"s{i + 1:02d}"
        self.ctx = Ctx()
        self.js, self.sons = [], []
        self.esconde, self.zera = [], []      # estados iniciais
        self.some, self.recolhe = [], []      # saída no fim (laço limpo)
        self.midias = {}                      # nome no assets -> caminho original
        self.videos = []
        self.dur = 5.0
        self.centro = not dados.get("topo")
        self.fundo_html = ""                  # mídia de tela cheia (fica atrás do cabeçalho e do texto)
        self.audio_video = []                 # vídeos cujo som entra na mixagem (lâmina com "som_video": true)
        self.palco_extra = ""

    # atalhos
    def anim(self, linha):
        self.js.append(linha)

    def som(self, t, chave, db=0.0, dur=None):
        if chave:
            self.sons.append((round(t, 3), chave, db, dur))

    def som_marca(self, t, txt):
        """Um único som por destaque, esticado para durar a varredura inteira: 0,45 s da 1ª palavra + 0,22 s por palavra seguinte."""
        n = max(1, n_pal(txt))
        self.som(t + 0.05, "marca", 0.0, 0.45 + 0.22 * (n - 1))  # 1º pixel aparece ~50 ms após o início do tween

    def revela(self, sel):
        self.esconde.append(sel)
        self.some.append(sel)

    def titulo(self, txt, nivel="normal", extra=""):
        base, minimo, mx = self.car.estilo["tit"][nivel]
        t = tamanho(txt, base, minimo, mx, self.car.estilo.get("fator", 0.53), self.car.larg_util)
        return f'<h1 class="tit tit-{nivel} {extra}" style="font-size:{t}px">{linhas(txt, self.ctx)}</h1>'

    def rotulo(self):
        r = self.d.get("rotulo")
        return f'<div class="rot">{SETA}<span>{esc(r)}</span></div>' if r else ""

    def txt(self, chave="texto"):
        t = self.d.get(chave)
        return f'<div class="txt">{paragrafos(t, self.ctx)}</div>' if t else ""

    def midia(self, caminho, cls="", zoom=True):
        """Copia a mídia pro projeto e devolve a tag. Vídeo vira clip mudo; foto ganha zoom lento."""
        if not caminho:
            return ""
        p = (self.car.pasta / Path(caminho).expanduser()).resolve()
        if not p.exists():
            falha(f"{self.sid}: não achei a mídia {caminho}")
        nome = f"m{len(self.midias) + 1}_{re.sub(r'[^a-zA-Z0-9.]+', '_', p.name)}"
        self.midias[nome] = p
        mid = f"{self.sid}m{len(self.midias)}"
        if self.d.get("recorte"):  # imagem sem fundo: o estilo solta do cartão ("esquerda" troca o canto)
            cls += " recorte esq" if self.d["recorte"] == "esquerda" else " recorte"
        if p.suffix.lower() in EXT_VIDEO:
            dur = self.car.duracao_video(p)
            self.videos.append(dur)
            if self.d.get("som_video"):
                self.audio_video.append(p)
            return (f'<div class="md {cls}"><video id="{mid}" class="clip" src="assets/{nome}" data-start="0" '
                    f'data-duration="{{DUR}}" muted playsinline></video></div>')
        if zoom:
            self.anim(f'A.zoom(tl, "#{mid}", 0, {{DUR}}, 1.06);')
        return f'<div class="md {cls}"><img id="{mid}" src="assets/{nome}" alt=""></div>'

    def ia(self):
        nome = self.car.roteiro.get("ia", "claude").lower()
        svg = (MOTOR / "icones" / ("openai.svg" if nome == "chatgpt" else "claude.svg")).read_text(encoding="utf-8")
        svg = re.sub(r"<title>.*?</title>", "", svg)
        return ("ChatGPT" if nome == "chatgpt" else "Claude"), svg, nome

    # ---------------- tipos de lâmina

    def capa(self):
        d = self.d
        self.centro = True
        h = self.rotulo() + self.midia(d.get("midia"), "md-capa") + self.titulo(d["titulo"], "capa")
        if d.get("sub"):
            h += f'<div class="sub">{inline(d["sub"], self.ctx)}</div>'
        t = 0.3
        if self.ctx.n_risc:
            self.anim(f'A.risca(tl, ".rl", {t});')
            for k in range(len(re.findall(r"~(.+?)~", d["titulo"]))):
                self.som(t + 0.05 + 0.18 * k, "risca")
            t += 0.35
        # destaque do título: no ritmo do título; destaque do sub: só depois que o sub aparece (surge de 0,5 s)
        if n_pal(d["titulo"]):
            self.anim(f'A.marca(tl, ".tit .db", {t});')
            self.som_marca(t, d["titulo"])
        if d.get("sub"):
            self.revela(".sub")
            self.anim(f'A.surge(tl, ".sub", {t + 0.7});')
            if n_pal(d["sub"]):
                self.anim(f'A.marca(tl, ".sub .db", {t + 1.0});')
                self.som_marca(t + 1.0, d["sub"])
        self.dur = 5.0
        return h

    def texto(self):
        d = self.d
        cartao = f'<div class="cartao">{inline(d["cartao"], self.ctx)}</div>' if d.get("cartao") else ""
        h = self.rotulo() + self.titulo(d["titulo"]) + cartao + self.txt() + self.midia(d.get("midia"), "md-baixo")
        if cartao:
            self.revela(".cartao")
            self.anim('A.pop(tl, ".cartao", 0.7);')
            self.som(0.7, "pop")
        if self.ctx.n_dest:
            self.anim('A.marca(tl, ".palco .tit .db", 0.35);')
            self.som_marca(0.35, self.d.get("titulo", ""))
        self.revela(".palco .txt .p")
        self.anim('A.surge(tl, ".palco .txt .p", 0.8, 0.3);')
        if d.get("midia"):
            self.revela(".md-baixo")
            self.anim('A.pop(tl, ".md-baixo", 1.2);')
            self.som(1.2, "pop")
        if "*" in str(d.get("texto", "")).replace("**", ""):
            self.anim('A.marca(tl, ".palco .txt .db", 1.6);')
        self.dur = 5.5
        return h

    def lista(self):
        d = self.d
        itens = d["itens"]
        mk = d.get("marcador", "check")
        lis = []
        for k, it in enumerate(itens):
            m = CHECK if mk == "check" else (f"<b>{k + 1}</b>" if mk == "numero" else "<b></b>")
            lis.append(f'<li class="it" id="it{k}"><span class="mk mk-{mk}">{m}</span><span class="it-t">{inline(it, self.ctx)}</span></li>')
        h = self.rotulo() + self.titulo(d["titulo"]) + f'<ul class="lista">{"".join(lis)}</ul>' + self.txt()
        self.anim('A.marca(tl, ".palco .tit .db", 0.35);')
        if "*" in d["titulo"]:
            self.som_marca(0.35, self.d.get("titulo", ""))
        self.revela(".it")
        t0, passo = 0.8, 0.42
        for k in range(len(itens)):
            t = t0 + passo * k
            self.anim(f'A.surge(tl, "#it{k}", {t:.2f});')
            self.som(t, "item")
            if "~" in itens[k]:
                self.anim(f'A.risca(tl, "#it{k} .rl", {t + 0.3:.2f});')
                self.som(t + 0.35, "risca")
            if mk == "check":
                self.anim(f'A.desenha(tl, "#it{k} .ck-p", {t + 0.18:.2f});')
        tf = t0 + passo * len(itens)
        if d.get("texto"):
            self.revela(".palco > .txt")
            self.anim(f'A.surge(tl, ".palco > .txt", {tf + 0.2:.2f});')
        self.dur = round(tf + 2.6, 2)
        return h

    def compara(self):
        d = self.d
        cards = []
        for k, (chave, marca) in enumerate((("antes", XIS), ("depois", CHECK))):
            lis = "".join(f'<li class="cp-it"><span class="mk">{marca}</span><span>{inline(t, self.ctx)}</span></li>' for t in d[chave]["itens"])
            cards.append(f'<div class="cp cp-{chave}" id="cp{k}"><span class="cp-rot">{esc(d[chave]["rotulo"])}</span><ul>{lis}</ul></div>')
        h = self.rotulo() + self.titulo(d["titulo"]) + "".join(cards) + self.txt()
        if "*" in d["titulo"]:
            self.anim('A.marca(tl, ".palco .tit .db", 0.35);')
            self.som_marca(0.35, d["titulo"])
        for k, t in enumerate((0.8, 1.8)):
            self.revela(f"#cp{k}")
            self.anim(f'A.surge(tl, "#cp{k}", {t});')
            self.som(t, "item" if k == 0 else "pop")
        if d.get("texto"):
            self.revela(".palco > .txt")
            self.anim('A.surge(tl, ".palco > .txt", 2.5);')
        self.dur = 6.5
        return h

    def prompt(self):
        d = self.d
        nome, svg, _ = self.ia()
        p = d["prompt"]
        anexo = (f'<div class="anexo" id="anexo"><span class="anexo-ic">{CLIPE}</span><span>{esc(d["anexo"])}</span></div>'
                 if d.get("anexo") else "")
        resp = (f'<div class="jan-resp" id="resp"><span class="ia-ic">{svg}</span><span>{inline(d["resposta"], self.ctx)}</span></div>'
                if d.get("resposta") else "")
        digitado = letras(p, ' id="ptxt"')
        jan = (f'<div class="jan"><div class="jan-topo"><span class="ia-ic">{svg}</span><span class="jan-nome">{nome}</span>'
               f'<span class="jan-bot"><i></i><i></i><i></i></span></div>'
               f'<div class="jan-campo"><div class="jan-txt">{digitado}</div>{anexo}'
               f'<div class="jan-pe"><span class="jan-mod">{esc(d.get("modelo", ""))}</span><span class="enviar" id="enviar">{ENVIAR}</span></div></div>'
               f'{resp}</div>')
        h = self.rotulo() + self.titulo(d["titulo"]) + self.txt() + jan
        if "*" in d["titulo"]:
            self.anim('A.marca(tl, ".palco .tit .db", 0.35);')
            self.som_marca(0.35, self.d.get("titulo", ""))
        t = 0.7
        if d.get("texto"):
            self.revela(".palco > .txt")
            self.anim('A.surge(tl, ".palco > .txt", 0.55);')
        dig = min(3.2, max(1.2, len(p) / 38))
        self.anim(f'A.digita(tl, "#ptxt", {t}, {dig:.2f});')
        self.some.append("#ptxt .dig-vivo")
        n = len(p)
        for k in range(0, n, 4):
            self.som(t + dig * k / n, "tecla", -4)
        t += dig
        if anexo:
            self.revela("#anexo")
            self.anim(f'A.pop(tl, "#anexo", {t + 0.05:.2f});')
            self.som(t + 0.05, "pop")
            t += 0.4
        self.anim(f'A.aperta(tl, "#enviar", {t + 0.3:.2f});')
        self.som(t + 0.3, "enviar")
        t += 0.3
        if resp:
            self.revela("#resp")
            self.anim(f'A.surge(tl, "#resp", {t + 0.7:.2f});')
            self.som(t + 0.7, "resposta")
            t += 0.7
        self.anim(f'A.pisca(tl, ".cur", 0, {{DUR}});')
        self.dur = round(t + 2.6, 2)
        return h

    def chat(self):
        d = self.d
        nome, svg, _ = self.ia()
        av = self.car.avatar_tag("av-msg")
        msgs, t, k = [], 0.7, 0
        for k, m in enumerate(d["mensagens"]):
            eu = m.get("de", "eu") == "eu"
            corpo = inline(m["texto"], self.ctx).replace("\n", "<br>")
            if eu:
                msgs.append(f'<div class="msg eu" id="msg{k}"><div class="bolha" id="b{k}">{corpo}</div>{av}</div>')
                self.revela(f"#msg{k}")
                self.anim(f'A.desliza(tl, "#msg{k}", {t:.2f}, 50);')
                self.som(t, "msg")
                if "~" in m["texto"]:
                    self.anim(f'A.risca(tl, "#b{k} .rl", {t + 0.5:.2f});')
                t += 0.9 + len(m["texto"]) / 70
            else:
                msgs.append(f'<div class="msg ia" id="msg{k}"><span class="ia-ic">{svg}</span><div class="bolha-caixa">'
                            f'<div class="bolha" id="b{k}">{corpo}</div>'
                            f'<div class="bolha pontos" id="p{k}"><b></b><b></b><b></b></div></div></div>')
                self.revela(f"#msg{k} .ia-ic")
                self.revela(f"#b{k}")
                self.esconde.append(f"#p{k}")
                self.anim(f'A.pop(tl, "#msg{k} .ia-ic, #p{k}", {t:.2f});')
                self.anim(f'A.pontos(tl, "#p{k}", {t:.2f}, 0.8);')
                self.anim(f'A.some(tl, "#p{k}", {t + 0.85:.2f});')
                self.anim(f'A.surge(tl, "#b{k}", {t + 0.95:.2f});')
                self.som(t + 0.95, "msg2")
                if "~" in m["texto"]:
                    self.anim(f'A.risca(tl, "#b{k} .rl", {t + 1.45:.2f});')
                t += 1.6 + len(m["texto"]) / 70
        janela = (f'<div class="chat"><div class="chat-topo"><span class="ia-ic">{svg}</span><span>{nome}</span></div>'
                  f'<div class="chat-corpo">{"".join(msgs)}</div></div>')
        h = self.rotulo() + self.titulo(d["titulo"]) + self.txt() + janela
        if "*" in d["titulo"]:
            self.anim('A.marca(tl, ".palco .tit .db", 0.35);')
            self.som_marca(0.35, self.d.get("titulo", ""))
        self.dur = round(t + 2.0, 2)
        return h

    def antes_depois(self):
        d = self.d
        rot = d.get("rotulos", ["Antes", "Depois"])
        cards = []
        for k, chave in enumerate(("antes", "depois")):
            cards.append(f'<div class="ad-card ad-{chave}">{self.midia(d[chave], "ad-md", zoom=False)}'
                         f'<span class="ad-rot" id="adr{k}">{esc(rot[k])}</span></div>')
        if d.get("proporcao"):
            cards = [c.replace('class="md ad-md"', f'class="md ad-md" style="aspect-ratio:{esc(d["proporcao"])}"') for c in cards]
        num = ""
        if d.get("de") and d.get("para"):
            num = (f'<div class="ad-num"><span class="risc"><span class="rw"><i class="rl"></i><span class="rt">{esc(d["de"])}</span></span></span>'
                   f'<span class="ad-seta">{SETA}</span><span class="ad-para" id="adpara">{esc(d["para"])}</span></div>')
        h = (self.rotulo() + self.titulo(d["titulo"]) + self.txt() +
             f'<div class="ad">{cards[0]}<span class="ad-meio" id="admeio">{SETA}</span>{cards[1]}</div>' + num)
        if "*" in d["titulo"]:
            self.anim('A.marca(tl, ".palco .tit .db", 0.35);')
            self.som_marca(0.35, self.d.get("titulo", ""))
        self.revela("#adr0")
        self.revela("#adr1")
        self.anim('A.pop(tl, "#adr0", 0.6);')
        self.som(0.6, "pop")
        self.anim('A.pulo(tl, "#admeio", 1.0);')
        self.anim('A.pop(tl, "#adr1", 1.15);')
        self.som(1.15, "pop")
        if num:
            self.anim('A.risca(tl, ".ad-num .rl", 1.6);')
            self.som(1.6, "risca")
            self.revela("#adpara")
            self.anim('A.pop(tl, "#adpara", 1.95);')
            self.som(1.95, "palavra")
        self.dur = max(5.5, min(15.0, max(self.videos))) if self.videos else 5.5
        return h

    def tela_cheia(self):
        """Vídeo ou foto ocupando a lâmina inteira, com um cartão de rótulo/título por cima (vitrine de exemplos)."""
        d = self.d
        self.fundo_html = f'<div class="tc-fundo">{self.midia(d["midia"], "tc-md")}</div><div class="tc-veu"></div>'
        partes = self.rotulo()
        if d.get("titulo"):
            partes += self.titulo(d["titulo"], "pequeno", "tit-tc")
        partes += self.txt()
        self.centro = False
        self.palco_extra = " tc-palco" + (" tc-topo" if d.get("posicao") == "topo" else "")
        if "*" in str(d.get("titulo", "")):
            self.anim('A.marca(tl, ".palco .tit .db", 0.4);')
            self.som(0.4, "marca")
        self.dur = max(4.0, min(15.0, max(self.videos))) if self.videos else 5.0
        return f'<div class="tc-cartao" id="tccartao">{partes}</div>' if partes else ""

    def midia_cheia(self):
        d = self.d
        h = self.rotulo() + self.titulo(d["titulo"]) + self.txt() + self.midia(d["midia"], "md-grande")
        if "*" in d["titulo"]:
            self.anim('A.marca(tl, ".palco .tit .db", 0.35);')
            self.som_marca(0.35, self.d.get("titulo", ""))
        if d.get("texto"):
            self.revela(".palco > .txt")
            self.anim('A.surge(tl, ".palco > .txt", 0.7);')
        self.dur = max(5.0, min(15.0, max(self.videos))) if self.videos else 5.0
        return h

    def numero(self):
        d = self.d
        self.centro = True
        n = numero(d["numero"])
        if n:
            v, casas = n
            cont = f'<span class="cont" data-de="0" data-ate="{v}" data-casas="{casas}" data-fim="{esc(d["numero"])}">{esc(d["numero"])}</span>'
        else:
            cont = f'<span class="cont">{esc(d["numero"])}</span>'
        big = (f'<div class="num-grande" id="numg"><span class="pre">{esc(d.get("prefixo", ""))}</span>{cont}'
               f'<span class="suf">{esc(d.get("sufixo", ""))}</span></div>')
        h = self.rotulo() + big + self.titulo(d["titulo"], "pequeno") + self.txt()
        if n:
            self.anim('A.conta(tl, ".cont", 0.35, 1.4);')
            for k in range(12):
                self.som(0.35 + 1.3 * (1 - (1 - k / 12) ** 2), "conta", -6)
        self.anim('A.pulo(tl, "#numg", 1.8);')
        self.som(1.8, "palavra")
        if "*" in d["titulo"]:
            self.anim('A.marca(tl, ".palco .tit .db", 2.1);')
            self.som(2.1, "marca")
        if d.get("texto"):
            self.revela(".palco > .txt")
            self.anim('A.surge(tl, ".palco > .txt", 2.4);')
        self.dur = 5.5
        return h

    def cta(self):
        d = self.d
        self.centro = True
        pal = d["palavra"]
        vis = f"“{pal}”" if self.car.estilo.get("aspas") else pal
        av = self.car.avatar_tag("av")
        arroba = self.car.perfil.get("arroba", "")
        h = self.titulo(d["titulo"], "normal", "tit-cta") if d.get("titulo") else ""
        verbo = d.get("verbo", "Comenta")
        util, fa = self.car.larg_util, self.car.estilo.get("fator_cta", 0.64)
        uma = util / (len(verbo + " " + vis) * fa)
        if uma >= 74:
            cls, tam = "cta-linha", min(96, int(uma))
        else:
            cls, tam = "cta-linha duas", min(150, int(util / (len(vis) * fa)))
        h += (f'<div class="{cls}" style="font-size:{tam}px"><span class="cta-com">{esc(verbo)}</span> '
              f'<span class="cta-pal" id="ctapal"><i class="db cta-db"></i><span class="cta-t">{esc(vis)}</span></span></div>')
        h += self.txt()
        dm = d.get("dm")
        digitado = letras(pal, ' id="cmtxt"')
        h += (f'<div class="coment"><div class="cm-campo">{av}<span class="cm-txt"><span class="cm-ph" id="cmph">Adicione um comentário...</span>{digitado}</span>'
              f'<span class="cm-pub" id="cmpub">Publicar</span></div>')
        if dm:
            h += (f'<div class="dm" id="dm">{av}<div class="dm-txt"><span class="dm-de"><b>{esc(arroba)}</b> te enviou uma mensagem · agora</span>'
                  f'<span class="dm-msg">{inline(dm, self.ctx)}</span></div><span class="dm-ic">{AVIAO}</span></div>')
        h += "</div>"
        self.zera.append(".cta-db")
        self.recolhe.append(".cta-db")
        self.anim('A.marca(tl, ".cta-db", 0.35, 0.4);')
        self.som_marca(0.35, self.d.get("titulo", ""))
        self.anim('A.pulo(tl, "#ctapal", 0.85);')
        self.som(0.85, "palavra")
        if "*" in str(d.get("titulo", "")):
            self.anim('A.marca(tl, ".palco .tit .db", 1.1);')
        dig = max(0.4, len(pal) * 0.08)
        self.anim('tl.to("#cmph", { opacity: 0, duration: 0.08 }, 1.42);')
        self.anim(f'A.digita(tl, "#cmtxt", 1.5, {dig:.2f});')
        for k in range(len(pal)):
            self.som(1.5 + dig * k / len(pal), "tecla", -4)
        t = 1.5 + dig + 0.35
        self.some.append("#cmtxt .dig-vivo")
        self.anim(f'A.aperta(tl, "#cmpub", {t:.2f});')
        self.som(t, "enviar")
        if dm:
            self.revela("#dm")
            self.anim(f'A.desliza(tl, "#dm", {t + 0.8:.2f}, 0);')
            self.anim(f'A.surge(tl, "#dm", {t + 0.8:.2f});')
            self.som(t + 0.8, "notif")
        self.anim('A.pisca(tl, ".cur", 0, {DUR});')
        self.dur = round(t + 3.4, 2)
        return h

    TIPOS = {"capa": "capa", "texto": "texto", "lista": "lista", "prompt": "prompt", "chat": "chat",
             "antes_depois": "antes_depois", "midia": "midia_cheia", "tela_cheia": "tela_cheia", "numero": "numero", "cta": "cta", "compara": "compara"}

    OBRIGATORIOS = {"capa": ["titulo"], "texto": ["titulo"], "lista": ["titulo", "itens"], "prompt": ["titulo", "prompt"],
                    "chat": ["titulo", "mensagens"], "antes_depois": ["titulo", "antes", "depois"], "midia": ["titulo", "midia"],
                    "tela_cheia": ["midia"], "numero": ["numero", "titulo"], "cta": ["palavra"], "compara": ["titulo", "antes", "depois"]}

    TEXTOS = ("titulo", "sub", "texto", "rotulo", "prompt", "modelo", "anexo", "resposta", "palavra", "verbo", "dm",
              "numero", "prefixo", "sufixo", "nome", "proporcao", "de", "para", "midia", "antes", "depois", "cartao")

    def confere(self, tipo):
        faltam = [c for c in self.OBRIGATORIOS[tipo] if not self.d.get(c)]
        if faltam:
            falha(f"{self.sid} ({tipo}): faltou {', '.join(faltam)} no roteiro.json")
        if tipo == "chat":
            for k, m in enumerate(self.d["mensagens"]):
                if not isinstance(m, dict) or not m.get("texto"):
                    falha(f"{self.sid} (chat): a mensagem {k + 1} não tem \"texto\"")
        for c in self.TEXTOS:
            if tipo == "compara" and c in ("antes", "depois"):  # aqui são os dois cartões, conferidos abaixo
                continue
            if self.d.get(c) is not None and not isinstance(self.d[c], str):
                falha(f"{self.sid} ({tipo}): \"{c}\" precisa ser texto entre aspas, veio {json.dumps(self.d[c], ensure_ascii=False)}")
        if tipo == "lista" and not (isinstance(self.d["itens"], list) and all(isinstance(x, str) and x for x in self.d["itens"])):
            falha(f"{self.sid} (lista): \"itens\" precisa ser uma lista de textos, ex. [\"Item 1\", \"Item 2\"]")
        for c, ok in (("marcador", ("check", "numero", "ponto")), ("posicao", ("topo",))):
            if self.d.get(c) is not None and self.d[c] not in ok:
                falha(f"{self.sid} ({tipo}): \"{c}\" aceita {', '.join(ok)}, veio \"{self.d[c]}\"")
        if tipo == "compara":
            for c in ("antes", "depois"):
                lado = self.d[c]
                itens = lado.get("itens") if isinstance(lado, dict) else None
                if not (itens and isinstance(itens, list) and all(isinstance(x, str) and x for x in itens) and isinstance(lado.get("rotulo"), str)):
                    falha(f"{self.sid} (compara): \"{c}\" precisa ser {{\"rotulo\": \"...\", \"itens\": [\"...\"]}}")
        rot = self.d.get("rotulos")
        if tipo == "antes_depois" and rot is not None and len(rot) != 2:
            falha(f"{self.sid} (antes_depois): \"rotulos\" precisa de 2 textos, veio {len(rot)}")

    def avisos(self):
        """Limites de referencias/roteiro.md. Só avisa: o motor encolhe o texto, mas passar disso costuma ler mal."""
        d, tipo, out = self.d, self.d.get("tipo", "texto"), []
        pal = lambda s: len(limpo(str(s)).split())

        def maximo(campo, n, unidade="palavras", medida=pal):
            if d.get(campo) and medida(d[campo]) > n:
                out.append(f"\"{campo}\" com {medida(d[campo])} {unidade} (máx. {n})")

        maximo("titulo", 8 if tipo == "tela_cheia" else 12)
        maximo("sub", 10)
        maximo("prompt", 300, "caracteres", len)
        if d.get("texto"):
            ps = [p for p in str(d["texto"]).split("\n\n") if p.strip()]
            if len(ps) > 3:
                out.append(f"\"texto\" com {len(ps)} parágrafos (máx. 3)")
        if tipo == "lista":
            n = len(d["itens"])
            if not 3 <= n <= 6:
                out.append(f"{n} itens (o ideal é de 3 a 6)")
            out += [f"item {k + 1} com {pal(it)} palavras (máx. 6)" for k, it in enumerate(d["itens"]) if pal(it) > 6]
        if tipo == "chat" and not 2 <= len(d["mensagens"]) <= 4:
            out.append(f"{len(d['mensagens'])} mensagens (o ideal é de 2 a 4)")
        if tipo == "cta":
            p = d["palavra"]
            if len(p) > 10 or not re.fullmatch(r"[A-Za-z0-9]+", p):
                out.append(f"palavra \"{p}\": use até 10 letras, sem acento e sem espaço (a automação erra)")
        dest = sum(pal(m) for c in ("titulo", "sub", "texto") for m in re.findall(r"(?<!\*)\*([^*]+)\*(?!\*)", str(d.get(c) or "")))
        if dest > 3:
            out.append(f"{dest} palavras em *destaque* (máx. 3)")
        return out

    def monta(self):
        tipo = self.d.get("tipo", "texto")
        if tipo not in self.TIPOS:
            falha(f"{self.sid}: tipo '{tipo}' não existe. Tipos: {', '.join(self.TIPOS)}")
        self.confere(tipo)
        corpo = getattr(self, self.TIPOS[tipo])()
        if tipo != "capa" and "~" in json.dumps({k: self.d.get(k) for k in ("titulo", "texto")}, ensure_ascii=False):
            self.anim('A.risca(tl, ".palco .tit .rl", 0.25);')
            self.anim('A.risca(tl, ".palco > .txt .rl", 1.3);')
            self.som(0.25, "risca")
        if self.d.get("duracao"):
            self.dur = float(self.d["duracao"])
        dur = round(self.dur, 2)
        # destaques e riscos começam recolhidos e recolhem no fim
        self.zera += [".palco .db:not(.cta-db)", ".palco .rl"]
        self.recolhe += [".palco .db:not(.cta-db)", ".palco .rl"]
        car = self.car
        tipo_lam = self.d.get("tipo", "texto")
        ultima = " ultima" if self.i + 1 == len(car.laminas) else ""
        chrome = car.chrome(self.i)
        js = [f"window.ESTILO = {json.dumps(car.estilo.get('motion', {}))};"]
        corpo_js = [
            'const tl = gsap.timeline({ paused: true });',
            *[f'A.esconde("{s}");' for s in self.esconde],
            *[f'A.zeraX("{s}");' for s in self.zera],
            *self.js,
            f'if (window.ESTILO_ANIMA) window.ESTILO_ANIMA(tl, {dur}, A, {self.i}, "{tipo_lam}");',
            f'A.cutuca(tl, ".rod .seta", 1.0, {max(1.0, dur - 2.0)});',
            f'A.flutua(tl, ".flutua", 0, {dur});',
            # nada sai no fim: o último quadro é a lâmina completa (dono, 04/12/2026)
            f'tl.set({{}}, {{}}, {dur});',
            'window.__timelines = window.__timelines || {}; window.__timelines["main"] = tl;',
            'A.prepara();',
        ]
        corpo = corpo.replace("{DUR}", str(dur))
        fundo_html = self.fundo_html.replace("{DUR}", str(dur))
        corpo_js = [l.replace("{DUR}", str(dur)) for l in corpo_js]
        script_estilo = '<script src="assets/estilo.js"></script>' if (car.dir_estilo / "estilo.js").exists() else ""
        H = car.altura
        fontes = "\n".join(car.fontface())
        classe = ("palco centro" if self.centro else "palco") + self.palco_extra
        tipo_cls = "t-" + self.d.get("tipo", "texto")
        doc = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={LARGURA}, height={H}" />
<script src="assets/gsap.min.js"></script>
<style>
{fontes}
:root {{ --W: {LARGURA}px; --H: {H}px; }}
{(MOTOR / "base.css").read_text(encoding="utf-8")}
{car.css}
</style>
</head>
<body>
<div id="root" class="{tipo_cls} n{self.i + 1}{ultima} ia-{car.roteiro.get('ia', 'claude').lower()}" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{LARGURA}" data-height="{H}">
<div class="fundo"></div>
{fundo_html}
{chrome}
<div class="{classe}">
{corpo}
</div>
<audio id="sfx" src="assets/audio.wav" data-start="0" data-duration="{dur}" data-track-index="9" data-volume="1"></audio>
</div>
<script>
{chr(10).join(js)}
</script>
<script src="assets/motor.js"></script>
{script_estilo}
<script>
{chr(10).join(corpo_js)}
</script>
</body>
</html>
"""
        pasta = car.pasta / "laminas" / self.sid
        (pasta / "assets").mkdir(parents=True, exist_ok=True)
        for velho in (pasta / "assets").glob("m*_*"):
            velho.unlink()
        for nome, p in self.midias.items():
            shutil.copy2(p, pasta / "assets" / nome)
        car.copia_comuns(pasta)
        (pasta / "index.html").write_text(doc, encoding="utf-8")
        (pasta / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "assets"}, "media": {"autoProxy": True}}, indent=2), encoding="utf-8")
        (pasta / "lamina.json").write_text(json.dumps({"dur": dur, "parada": bool(self.d.get("parada")),
                                                       "tipo": self.d.get("tipo"), "nome": car.nome_arquivo(self.i)}, ensure_ascii=False), encoding="utf-8")
        car.mixa(self.sons, dur, pasta / "assets" / "audio.wav", self.audio_video)
        return dur


# ---------------------------------------------------------------- carrossel

class Carrossel:
    def __init__(self, pasta):
        self.pasta = Path(pasta).resolve()
        arq = self.pasta / "roteiro.json"
        if not arq.exists():
            falha(f"não achei {arq}")
        try:
            self.roteiro = json.loads(arq.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            falha(f"roteiro.json com erro na linha {e.lineno}: {e.msg}")
        nome = self.roteiro.get("estilo", "editorial")
        self.dir_estilo = ESTILOS / nome
        if not self.dir_estilo.exists():
            falha(f"estilo '{nome}' não existe. Estilos: {', '.join(sorted(p.name for p in ESTILOS.iterdir() if p.is_dir()))}")
        self.estilo = json.loads((self.dir_estilo / "estilo.json").read_text(encoding="utf-8"))
        self.css = (self.dir_estilo / "estilo.css").read_text(encoding="utf-8")
        self.chrome_html = (self.dir_estilo / "chrome.html").read_text(encoding="utf-8")
        self.altura = FORMATOS.get(self.roteiro.get("formato", "3:4"), 1440)
        self.larg_util = LARGURA - 2 * self.estilo.get("margem", 108)
        self.perfil = self.roteiro.get("perfil", {})
        foto = self.perfil.get("foto")
        self.foto = (self.pasta / Path(foto).expanduser()) if foto else None
        self.avatar_arq = "avatar.png" if self.foto and self.foto.exists() else "avatar.svg"
        self.laminas = self.roteiro.get("laminas", [])
        if not self.laminas:
            falha("o roteiro não tem lâminas")
        if len(self.laminas) > 20:
            falha(f"o roteiro tem {len(self.laminas)} lâminas e o Instagram aceita no máximo 20")
        self._ef = None

    # ---- partes comuns
    def fontface(self):
        out = []
        for f in self.estilo.get("fontes", []):
            fam, arq = f["familia"], f["arquivo"]
            fmt = "woff2" if arq.endswith(".woff2") else "truetype"
            extra = f' font-weight: {f["peso"]};' if f.get("peso") else ""
            extra += f' font-style: {f["estilo"]};' if f.get("estilo") else ""
            extra += f' unicode-range: {f["faixa"]};' if f.get("faixa") else ""
            out.append(f'@font-face {{ font-family: "{fam}"; src: url("assets/fonts/{arq}") format("{fmt}");{extra} font-display: block; }}')
        return out

    def avatar_tag(self, cls):
        return f'<img class="{cls}" src="assets/{self.avatar_arq}" alt="">'

    def chrome(self, i):
        n, total = i + 1, len(self.laminas)
        ultima = n == total
        nome = self.perfil.get("nome", "")
        partes = nome.split(" ", 1) + [""]
        troca = {
            "AVATAR": self.avatar_tag("av"),
            "ARROBA": esc(self.perfil.get("arroba", "")),
            "NOME": esc(nome), "NOME1": esc(partes[0]), "NOME2": esc(partes[1]),
            "TEMA": esc(self.roteiro.get("tema", "")),
            "TEMA1": esc(self.roteiro.get("tema", "").split(" ", 1)[0]),
            "TEMA2": esc((self.roteiro.get("tema", "").split(" ", 1) + [""])[1]),
            "SELO": SELO if self.perfil.get("verificado") else "",
            "NUM": f"{n:02d}", "TOTAL": f"{total:02d}", "N": str(n), "T": str(total),
            "ARRASTA": "" if ultima else f'<span class="arrasta">{esc(self.estilo.get("arrasta", "Arrasta"))} {SETA}</span>',
            "SETA": "" if ultima else SETA,
            "BARRAS": "".join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(total)),
            "ULTIMA": "ultima" if ultima else "",
            "IA": "ChatGPT" if self.roteiro.get("ia", "claude").lower() == "chatgpt" else "Claude",
            "ROTULO": esc(self.laminas[i].get("rotulo") or self.roteiro.get("tema", "")),
            "FANTASMA": esc(self.laminas[i].get("fantasma", "")),
            "I": str(i),
        }
        h = self.chrome_html
        for k, v in troca.items():
            h = h.replace("{{" + k + "}}", v)
        return h

    def copia_comuns(self, pasta):
        a = pasta / "assets"
        (a / "fonts").mkdir(parents=True, exist_ok=True)
        shutil.copy2(MOTOR / "vendor" / "gsap.min.js", a / "gsap.min.js")
        shutil.copy2(MOTOR / "motor.js", a / "motor.js")
        if (self.dir_estilo / "estilo.js").exists():
            shutil.copy2(self.dir_estilo / "estilo.js", a / "estilo.js")
        for f in self.estilo.get("fontes", []):
            shutil.copy2(MOTOR / "fontes" / f["arquivo"], a / "fonts" / f["arquivo"])
        for p in (self.dir_estilo / "pecas").glob("*") if (self.dir_estilo / "pecas").exists() else []:
            shutil.copy2(p, a / p.name)
        foto = self.perfil.get("foto")
        if self.avatar_arq == "avatar.png":
            r = roda([ferramenta("ffmpeg"), "-v", "error", "-y", "-i", str(self.foto), "-vf",
                      "crop='min(iw,ih)':'min(iw,ih)',scale=240:240", "-frames:v", "1", str(a / "avatar.png")])
            if r.returncode:
                falha(f"não consegui ler a foto de perfil {foto}: {r.stderr[-300:]}")
        else:
            # sem foto: círculo cinza com a inicial
            letra = esc((self.perfil.get("nome") or self.perfil.get("arroba") or "?")[0].upper())
            (a / "avatar.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">'
                '<circle cx="120" cy="120" r="120" fill="#8A877F"/><text x="120" y="160" text-anchor="middle" '
                f'font-family="Helvetica, Arial, sans-serif" font-weight="700" font-size="112" fill="#fff">{letra}</text></svg>', encoding="utf-8")

    def nome_arquivo(self, i):
        d = self.laminas[i]
        base = d.get("nome") or limpo(d.get("titulo") or d.get("palavra") or d.get("tipo", ""))
        base = base.split("\n")[0].lower()
        for a, b in zip("áàâãéêíóôõúüç", "aaaaeeiooouuc"):
            base = base.replace(a, b)
        base = re.sub(r"[^a-z0-9]+", "_", base).strip("_")[:40] or "lamina"
        return f"{i + 1:02d}_{base}"

    def duracao_video(self, p):
        r = roda([ferramenta("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)])
        try:
            return round(float(r.stdout.strip()), 2)
        except ValueError:
            return 5.0

    # ---- som
    def efeitos(self):
        if self._ef is None:
            arq = EFEITOS / "efeitos.json"
            self._ef = json.loads(arq.read_text(encoding="utf-8"))["efeitos"] if arq.exists() else {}
        return self._ef

    def tem_audio(self, p):
        r = roda([ferramenta("ffprobe"), "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(p)])
        return bool(r.stdout.strip())

    def mixa(self, sons, dur, saida, videos=()):
        ff = ferramenta("ffmpeg")
        mapa = self.estilo.get("sons", {})
        ef = self.efeitos()
        entradas, filtros, k = [], [], 0
        if self.roteiro.get("som", True) and ef:
            uso = {}
            for t, chave, db, dsom in sons:
                opc = mapa.get(chave)
                if not opc:
                    continue
                lista = opc["ids"] if isinstance(opc, dict) else [opc]
                vol = (opc.get("db", 0) if isinstance(opc, dict) else 0) + db
                sid = lista[uso.get(chave, 0) % len(lista)]
                uso[chave] = uso.get(chave, 0) + 1
                info = ef.get(sid)
                if not info:
                    continue
                # "tempo" < 1 estica o efeito (atempo) para durar tanto quanto a varredura; a âncora estica junto
                tempo = opc.get("tempo", 1.0) if isinstance(opc, dict) else 1.0
                if dsom and isinstance(opc, dict) and "tempo" in opc and info.get("duracao_s"):
                    tempo = max(0.25, min(1.0, info["duracao_s"] / dsom))
                ancora = info.get("anchor_s", 0) / tempo
                if dsom:
                    ancora = min(ancora, 0.06)  # som esticado: começa junto da varredura, não com o pico dela
                atraso = max(0, int(round((t - ancora) * 1000)))
                entradas += ["-i", str(EFEITOS / info["arquivo"])]
                esticar, tr = "", tempo
                while tr < 0.5:  # atempo aceita de 0,5 a 2: encadeia
                    esticar += ",atempo=0.5"; tr /= 0.5
                if tr != 1.0:
                    esticar += f",atempo={tr:.4f}"
                filtros.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo{esticar},volume={vol}dB,adelay={atraso}|{atraso}[a{k}]")
                k += 1
        com_voz = False
        for v in videos:
            if self.tem_audio(v):
                entradas += ["-i", str(v)]
                filtros.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=4dB[a{k}]")
                k += 1
                com_voz = True
        if k == 0:
            r = roda([ff, "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(dur), str(saida)])
            if r.returncode:
                falha(f"som mudo: {r.stderr[-400:]}")
            return
        filtros.append("".join(f"[a{j}]" for j in range(k)) + f"amix=inputs={k}:normalize=0:duration=longest,apad=whole_dur={dur}[m]")
        tmp = saida.with_suffix(".tmp.wav")
        r = roda([ff, "-v", "error", "-y", *entradas, "-filter_complex", ";".join(filtros), "-map", "[m]", "-t", str(dur), str(tmp)], timeout=120)
        if r.returncode:
            falha(f"mixagem: {r.stderr[-400:]}")
        if com_voz:
            # lâmina com o som do vídeo: volume de conversa (-15 LUFS), com teto em -1,5 dBFS
            r = roda([ff, "-v", "error", "-y", "-i", str(tmp), "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "pcm_s16le", str(saida)])
        else:
            # só efeitos: normaliza pelo pico, o efeito mais alto fica em -11 dBFS
            r = roda([ff, "-hide_banner", "-i", str(tmp), "-af", "volumedetect", "-f", "null", "-"])
            m = re.search(r"max_volume: (-?[\d.]+) dB", r.stderr)
            ganho = (-11.0 - float(m.group(1))) if m else 0.0
            r = roda([ff, "-v", "error", "-y", "-i", str(tmp), "-af", f"volume={ganho:.2f}dB", "-c:a", "pcm_s16le", str(saida)])
        tmp.unlink(missing_ok=True)
        if r.returncode:
            falha(f"volume da mixagem: {r.stderr[-400:]}")

    # ---- comandos
    def montar(self):
        (self.pasta / "laminas").mkdir(exist_ok=True)
        for i, d in enumerate(self.laminas):
            lam = Lamina(self, i, d)
            dur = lam.monta()
            print(f"  {lam.sid}  {d.get('tipo', 'texto'):<13} {dur:>5.1f} s  {'(parada)' if d.get('parada') else ''}")
            for a in lam.avisos():
                print(f"     aviso: {a}")
        n = len(self.laminas)
        if not 6 <= n <= 12:
            print(f"  aviso: {n} lâminas (o padrão é de 7 a 10; menos de 6 parece raso)")
        print(f"montado: {n} lâminas em {self.pasta / 'laminas'}")

    def lista_sids(self, pedidas):
        todas = [f"s{i + 1:02d}" for i in range(len(self.laminas))]
        return [s for s in todas if not pedidas or s in pedidas]

    def npx(self, *args, cwd=None):
        return roda([ferramenta("npx"), "--yes", HF, *args], cwd=cwd)

    def foto_final(self, sid, destino):
        pasta = self.pasta / "laminas" / sid
        meta = json.loads((pasta / "lamina.json").read_text(encoding="utf-8"))
        t = max(0.1, meta["dur"] - 0.6)
        tmp = Path(tempfile.mkdtemp(prefix="carrossel_"))
        try:
            r = self.npx("snapshot", str(pasta), "--at", f"{t:.2f}", "--no-end", "-o", str(tmp))
            pngs = sorted(tmp.glob("*.png"))
            if not pngs:
                print(f"  {sid}: snapshot falhou\n{r.stdout[-600:]}{r.stderr[-600:]}")
                return None
            shutil.move(str(pngs[0]), destino)
            return destino
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def previa(self, pedidas=()):
        trava = trava_render()
        try:
            self._previa(pedidas)
        finally:
            trava.close()

    def _previa(self, pedidas=()):
        prev = self.pasta / "previa"
        prev.mkdir(exist_ok=True)
        problemas = 0
        for sid in self.lista_sids(pedidas):
            pasta = self.pasta / "laminas" / sid
            r = self.npx("check", str(pasta), "--json")
            try:
                j = json.loads(r.stdout[r.stdout.index("{"):])
            except ValueError:
                j = None
            # só o que estraga a lâmina: erro de montagem, de execução e texto cortado/sobreposto
            erros = []
            if j is None:
                erros = [{"message": (r.stderr or r.stdout)[-300:]}]
            else:
                for parte in ("lint", "runtime", "layout"):
                    erros += [f for f in (j.get(parte) or {}).get("findings", []) if f.get("severity") == "error"]
            if erros:
                problemas += 1
                print(f"  {sid}: check com problema")
                for f in erros[:6]:
                    print("     -", (f.get("message") or f.get("code") or str(f))[:220])
            self.foto_final(sid, prev / f"{sid}.png")
            print(f"  {sid}: foto em previa/{sid}.png")
        self.folha(sorted(prev.glob("s*.png")), self.pasta / "previa.jpg")
        print(f"prévia: {self.pasta / 'previa.jpg'}" + (f"  ({problemas} lâmina(s) com aviso no check)" if problemas else ""))

    def folha(self, pngs, saida):
        if not pngs:
            return
        ff = ferramenta("ffmpeg")
        tmp = Path(tempfile.mkdtemp(prefix="folha_"))
        for k, p in enumerate(pngs):
            shutil.copy2(p, tmp / f"f{k + 1:02d}.png")
        cols = 4 if len(pngs) > 4 else len(pngs)
        lin = math.ceil(len(pngs) / cols)
        roda([ff, "-v", "error", "-y", "-framerate", "1", "-i", str(tmp / "f%02d.png"), "-vf",
              f"scale=360:-1,pad=iw+12:ih+12:6:6:color=0x222222,tile={cols}x{lin}:color=0x222222", "-frames:v", "1", "-q:v", "3", str(saida)])
        shutil.rmtree(tmp, ignore_errors=True)

    def render(self, pedidas=()):
        ent = self.pasta / "entrega"
        ent.mkdir(exist_ok=True)
        ff = ferramenta("ffmpeg")
        trava = trava_render()
        try:
            for sid in self.lista_sids(pedidas):
                pasta = self.pasta / "laminas" / sid
                meta = json.loads((pasta / "lamina.json").read_text(encoding="utf-8"))
                for velho in ent.glob(meta["nome"][:3] + "*"):
                    velho.unlink()
                if meta["parada"]:
                    self.foto_final(sid, ent / f"{meta['nome']}.png")
                    print(f"  {sid}: entrega/{meta['nome']}.png")
                    continue
                bruto = pasta / "renders" / "video.mp4"
                bruto.parent.mkdir(exist_ok=True)
                r = self.npx("render", str(pasta), "--quality", "delivery", "--fps", "30", "--workers", "3", "-o", str(bruto), "--quiet")
                if not bruto.exists():
                    falha(f"{sid}: render falhou\n{r.stdout[-800:]}{r.stderr[-800:]}")
                final = ent / f"{meta['nome']}.mp4"
                r = roda([ff, "-v", "error", "-y", "-i", str(bruto), "-i", str(pasta / "assets" / "audio.wav"), "-map", "0:v:0", "-map", "1:a:0",
                          "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(final)])
                if r.returncode:
                    falha(f"{sid}: juntar o som falhou: {r.stderr[-300:]}")
                print(f"  {sid}: entrega/{final.name}  ({final.stat().st_size / 1e6:.1f} MB)")
        finally:
            trava.close()
        prev = self.pasta / "previa"
        if prev.exists():
            self.folha(sorted(prev.glob("s*.png")), ent / "visao_geral.jpg")
        if self.roteiro.get("legenda"):
            (ent / "legenda.txt").write_text(self.roteiro["legenda"].strip() + "\n", encoding="utf-8")
        print(f"entregue em {ent}")


def trava_render():
    """Um render por vez no computador inteiro (o render abre vários Chrome e pesa)."""
    f = open(Path(tempfile.gettempdir()) / "carrossel_pro_render.lock", "w")
    try:
        import fcntl
        fcntl.flock(f, fcntl.LOCK_EX)
    except ImportError:
        import msvcrt  # Windows: LK_LOCK tenta por ~10 s e desiste com OSError, então repete até liberar
        while True:
            try:
                msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)
                break
            except OSError:
                pass
    return f


def novo(pasta, estilo):
    p = Path(pasta).resolve()
    if (p / "roteiro.json").exists():
        falha(f"{p / 'roteiro.json'} já existe")
    if not (ESTILOS / estilo / "estilo.json").exists():
        falha(f"estilo '{estilo}' não existe. Estilos: {', '.join(sorted(e.parent.name for e in ESTILOS.glob('*/estilo.json')))}")
    (p / "midia").mkdir(parents=True, exist_ok=True)
    ex = json.loads((MOTOR / "exemplo.json").read_text(encoding="utf-8"))
    ex["estilo"] = estilo
    salvo = Path.home() / ".carrossel-pro" / "perfil.json"
    if salvo.exists():
        ex["perfil"] = json.loads(salvo.read_text(encoding="utf-8"))
        aviso = f"perfil de {salvo}"
    else:
        aviso = f"sem perfil salvo: preencha \"perfil\" no roteiro ou crie {salvo}"
    (p / "roteiro.json").write_text(json.dumps(ex, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"criado {p / 'roteiro.json'} (estilo {estilo}, {aviso})")


def estilos():
    for p in sorted(ESTILOS.iterdir()):
        if (p / "estilo.json").exists():
            e = json.loads((p / "estilo.json").read_text(encoding="utf-8"))
            print(f"{p.name:<13} {e.get('descricao', '')}")


def main(argv):
    # Windows com saída redirecionada usa cp1252 e os acentos chegam quebrados
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8", errors="replace")
    if len(argv) < 2 or argv[1] in ("-h", "--help", "ajuda"):
        print(__doc__)
        return
    cmd, resto = argv[1], argv[2:]
    if cmd == "estilos":
        return estilos()
    if not resto:
        falha("faltou a pasta do carrossel")
    pasta, extra = resto[0], resto[1:]
    if cmd == "novo":
        if "--estilo" in extra and extra.index("--estilo") + 1 >= len(extra):
            falha("faltou o nome do estilo depois de --estilo")
        estilo = extra[extra.index("--estilo") + 1] if "--estilo" in extra else "editorial"
        return novo(pasta, estilo)
    car = Carrossel(pasta)
    if cmd == "montar":
        car.montar()
    elif cmd == "previa":
        car.previa(extra)
    elif cmd == "render":
        car.render(extra)
    elif cmd == "tudo":
        car.montar()
        car.previa()
        car.render()
    else:
        falha(f"comando '{cmd}' não existe")


if __name__ == "__main__":
    main(sys.argv)
