/* NALLON: movimento do spot. Palavras do título em sequência, imagem recortada subindo, palavra fantasma deslizando. */
(function () {
  const TINTA = "#111111", LARANJA = "#FF5C00";
  const q = (s) => Array.from(document.querySelectorAll(s));
  const root = document.getElementById("root");

  // o zoom lento do motor cortaria as bordas da tela do produto: só a imagem recortada ganha zoom
  const zoom = window.A.zoom;
  window.A.zoom = (tl, s, ...r) => (document.querySelector(s)?.closest(".md-baixo:not(.recorte)") ? null : zoom(tl, s, ...r));
  // título do fecho maior, como no spot (antes do A.cabe guardar o tamanho)
  q("#root.ultima .tit").forEach((t) => (t.style.fontSize = Math.min(128, parseFloat(t.style.fontSize) * 1.35) + "px"));
  // a imagem recortada sai do fluxo do texto e sangra no rodapé
  q(".palco .md.recorte").forEach((el) => root.appendChild(el));
  // palavra fantasma cabe em ~1000 px
  q(".fantasma").forEach((el) => {
    const n = el.textContent.trim().length;
    if (n) el.style.fontSize = Math.min(330, Math.floor(920 / (n * 0.66))) + "px";
  });
  // cada palavra do título vira um span, para entrar uma de cada vez
  q(".tit .ln").forEach((ln) => Array.from(ln.childNodes).forEach((no) => {
    if (no.nodeType !== 3) return no.querySelectorAll(".dw, .rw").forEach((w) => w.classList.add("pw"));
    const partes = no.textContent.split(/(\s+)/).map((t) => {
      if (!/\S/.test(t)) return document.createTextNode(t); // pontuação solta se move junto (quadro 0 é a capa na grade)
      const s = document.createElement("span");
      s.className = "pw";
      s.textContent = t;
      return s;
    });
    no.replaceWith(...partes);
  }));

  window.ESTILO_ANIMA = (tl, dur, A, i, tipo) => {
    const tem = (s) => q(s).length > 0;
    const capa = tipo === "capa", ultima = root.classList.contains("ultima");
    if (capa) {
      // o quadro 0 é a capa na grade do Instagram: nada começa invisível
      if (tem(".tit .pw")) tl.fromTo(".tit .pw", { y: 22 }, { y: 0, duration: 0.55, ease: "power3.out", stagger: 0.04 }, 0);
      if (tem(".tit .dest .pw")) tl.to(".tit .dest .pw", { keyframes: [{ y: -14, duration: 0.14 }, { y: 0, duration: 0.3 }], stagger: 0.16 }, 0.65);
      // a faixa também faz parte da capa: sem o fade do motor
      if (tem(".sub")) { tl.getTweensOf(q(".sub")).forEach((t) => t.kill()); gsap.set(".sub", { opacity: 1, y: 0 }); }
      if (tem(".md.recorte img")) tl.fromTo(".md.recorte img", { y: 80 }, { y: 0, duration: 0.9, ease: "back.out(1.5)" }, 0);
    } else {
      // no fecho o título já está no quadro 0: quem desliza não vê lâmina vazia
      if (tem(".tit .pw")) tl.fromTo(".tit .pw", { opacity: ultima ? 1 : 0, y: ultima ? 22 : 36 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out", stagger: 0.045 }, 0.05);
      if (tem(".tit .dt")) tl.fromTo(".tit .dt", { color: TINTA }, { color: LARANJA, duration: 0.35, stagger: 0.22 }, tipo === "numero" ? 2.1 : 0.55);
      if (tem(".md.recorte img")) tl.fromTo(".md.recorte img", { y: 260 }, { y: 0, duration: 0.8, ease: "back.out(1.4)" }, 1.2);
      if (tem(".palco .rot")) tl.fromTo(".palco .rot", { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: 0.4, ease: "power3.out" }, 0);
    }
    if (tem(".fantasma:not(:empty)")) tl.fromTo(".fantasma", { x: 70 }, { x: -40, duration: dur, ease: "none" }, 0);
    if (ultima) tl.fromTo(".autor", { scale: 0.8 }, { scale: 1, duration: 0.45, ease: "back.out(2)" }, 0.05);
  };
})();
