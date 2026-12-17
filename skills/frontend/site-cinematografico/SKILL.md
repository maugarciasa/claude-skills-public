---
name: site-cinematografico
description: 'Cria sites cinematográficos de rolagem para apresentar produto, serviço, marca ou evento: vídeo gerado por IA vira sequência de quadros num canvas que anda com a rolagem (GSAP ScrollTrigger + Lenis), estilo páginas de produto da Apple. Use quando pedirem site cinematográfico, scrollytelling, animação na rolagem, site de lançamento, "site tipo Apple" ou site com vídeo que anda conforme rola. Não use para sistemas, painéis ou landing pages de SaaS (para isso: design-sem-cara-de-ia).'
---

# Site cinematográfico

Referência completa: https://github.com/guilhermeforprojeto/site-cinematografico (docs/, exemplo/, ferramentas/). Sem internet, siga este resumo.

## Antes de começar

Se o pedido é sistema, painel, área logada ou landing page de SaaS, pare e sugira o [design-sem-cara-de-ia](https://github.com/guilhermeforprojeto/design-sem-cara-de-ia). Este roteiro é para **apresentar** algo.

## Passos (mostre o resultado e espere o "ok" a cada passo)

1. **Roteiro** em `ROTEIRO.md`: produto em uma frase, sensação, público, ação final, 3 cores (60-30-10), tipografia, e 3 a 5 cenas (uma ideia, uma animação e uma frase curta por cena). A última cena não se mexe.
2. **Imagens e vídeos:** imagem-chave de cada cena aprovada antes do vídeo. Vídeo de 5 a 8 s, câmera travada, fundo liso (ou verde para recortar), movimento lento, sem texto nem logo. O último quadro de uma cena é a imagem inicial da seguinte. Guarde os prompts no `ROTEIRO.md`.
3. **Quadros:** `python ferramentas/video_para_quadros.py video.mp4 quadros/cena1 --quadros 150 --largura 1600` e um conjunto para celular com `--quadros 90 --largura 800`.
4. **Código** (base: `exemplo/index.html`):
   - `<canvas>` + GSAP ScrollTrigger com `ease: 'none'`, `scrub` de 0,3 a 1, `pin: true`; Lenis ligado ao `ScrollTrigger.update`.
   - `devicePixelRatio` limitado a 2; redesenhar no `resize`.
   - Primeiro quadro com `preload`; depois carregar espalhado (1, 17, 33…) e preencher; quadro que falta usa o mais próximo pronto.
   - Texto é HTML por cima do canvas, nunca dentro do vídeo. Canvas com `role="img"` e `aria-label`.
5. **Layout sem mesmice:** nada de logo à esquerda + menu cheio + hero em duas colunas + três cartões com ícone. Use palco em tela cheia, marca pequena centralizada, tipografia grande, seções presas, rolagem horizontal, contador de cena e fechamento parado.
6. **Acessibilidade e peso:**
   - `prefers-reduced-motion: reduce` → sem Lenis, sem `pin`, um quadro parado por cena, texto visível.
   - Contraste de pelo menos 4,5:1 (WCAG) nos **3 temas** no mínimo; texto sobre vídeo só em área livre ou com faixa de fundo.
   - Até 60 KB por quadro no computador e 30 KB no celular; `100svh`, não `100vh`; pinos mais curtos no celular.
7. **Checklist final:** primeiro quadro sem tela branca, rolagem rápida sem canvas vazio, celular de 390 px, reduzir movimento, contraste nos 3 temas, console sem erros.

## Bibliotecas

GSAP 3.15.1 + ScrollTrigger (gratuito, inclusive uso comercial, licença própria da Webflow) e Lenis 1.3.30 (MIT), com versão fixa na CDN.
