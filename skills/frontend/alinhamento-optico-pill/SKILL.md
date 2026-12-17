---
name: alinhamento-optico-pill
description: Use when building or reviewing pill-shaped buttons, chips, badges or tags with icon and text (CSS border-radius 999px, Tailwind rounded-full, round icon-only buttons), when the icon looks off-center in the rounded end, the text looks closer to the edge than the padding says, or the component "looks right but not beautiful". Botão pílula, alinhamento óptico, ícone concêntrico.
---

# Alinhamento óptico de pílula

Fonte: vídeo de @josecarlosamorim.ai. **[vídeo]** = dito ou mostrado nele; **[derivado]** = acréscimo desta skill, medido no Chromium, Firefox e WebKit.

## Princípio [vídeo]

Bonito é conta, não gosto. Padding `.5em` / `1em` com raio 999 (botão de 40px) erra duas vezes: o ícone fica a 16px da ponta e a 8 do topo, fora do centro da curva; e a curva come os cantos, então o texto parece a ~12px da borda, não a 16. Sem regra, cada peça erra um pouco e o olho soma (no botão Tutor: 20 com "espaço igual nos dois lados" contra 21,6 com "ícone no centro da ponta").

## Receita

1. **Raio real:** `--r: calc(var(--altura) / 2)`, nunca 999px: com 999 o corte passa de 10 mil px [vídeo]. No Tailwind 4, `rounded-full` é `calc(infinity * 1px)`, sem raio para a conta. Altura por padding + line-height: `calc(2 * var(--py) + var(--lh))` [derivado].
2. **Ícone concêntrico:** mesma distância à ponta, ao topo e à base; o vídeo usa margem negativa `calc(var(--py) - var(--px))` até 8px [vídeo]. Geral: `(altura − ícone) / 2`; `--ic` é a caixa visível inteira, com borda e padding [derivado].
3. **Texto compensa a curva:** cada canto come `r²(1 − π/4)` (r 20: 2,15px); a ponta tem dois, faixa média ~4,3px, somada ao padding: 16 + 4,3 fecha o espaço visual em 16 [vídeo; o `--px-fim: calc(1em…` aparece cortado]. Por ponta: `2r²(1 − π/4) / altura`, que com r = altura/2 vira `r(1 − π/4)` [derivado].
   Canto menor (a referência vale só com r = altura/2): `--corte: calc(2 * var(--r) * var(--r) * (1 - pi / 4) / var(--altura))` (altura 48, r 12: 17,28). Sem aritmética tipada a conta fica inválida e o texto cola a 0: `@supports not (width: calc(1px * 1px / 1px)) { .btn.compacto { --corte: <número> } }`, depois da variante. Dispensável se < 0,4px (r ≤ 6, altura 40); em chip baixo não (altura 12, r 6: 1,29px) [derivado].
4. **Cada filho diz a sua `--ponta`**, e o ícone vai para frente, para trás ou some [vídeo, na fala]. O código do vídeo é por posição (`:first-child { --ponta: 8px }`, `:last-child { --ponta: 16px }`): com o ícone atrás, o texto fica a 8px, e o fim a 16, sem o corte. Abaixo, o ícone (`.icone`, `svg`, `img`) usa o passo 2, qualquer outro filho (texto, badge, kbd) usa o passo 3, e `:first-child`/`:last-child` só aplicam a margem [derivado].

## Referência [derivado]

```css
.btn {
  --altura: 2.5rem; --ic: 1.25rem; --px: 1rem;
  --r: calc(var(--altura) / 2);
  --corte: calc(var(--r) * (1 - pi / 4));
  display: inline-flex; align-items: center; justify-content: safe center; gap: .5rem;
  height: var(--altura); padding: 0; border: 0; border-radius: var(--r); box-sizing: border-box;
  white-space: nowrap;
}
.btn > :first-child { margin-inline-start: var(--ponta); }
.btn > :last-child  { margin-inline-end:   var(--ponta); }
.btn > * { --ponta: calc(var(--px) + var(--corte)); }
.btn > :is(.icone, svg, img) { --ponta: calc((var(--altura) - var(--ic)) / 2); width: var(--ic); height: var(--ic); flex-shrink: 0; box-sizing: border-box; }
```

Medido: ícone na frente ou atrás, 10/10/10/10; texto, badge e kbd a ~20,3 da ponta (20,28 no Chromium e no WebKit); só ícone, círculo 40×40; esticado, conteúdo centrado; sem largura, ícone a 10 (`center` puro o expulsa); `rtl` espelha. A regra do ícone precisa de especificidade maior que `.btn > *`, senão a ordem do CSS decide e ele vai a 20,28. Sem `pi`: 0.2146.

## Armadilhas [derivado, medidas]

| Erro | Efeito |
|---|---|
| `<button>` sem `border: 0` | borda de 2px: ícone a 12 da ponta, 10 do topo |
| Borda visível | soma nas pontas: subtraia de `--ponta` ou use `box-shadow: inset 0 0 0 1px` |
| Texto solto, sem `<span>` | não é `:last-child`: colado (0px) |
| Ícone com `display: none` (ou `<span hidden>`; `<svg hidden>` não esconde) | segue `:first-child`: texto a 0px; tire do DOM |
| Sem `nowrap` / ícone sem `flex-shrink: 0` | texto quebra / ícone encolhe (20 → ~12px) |
| Esticado com `justify-content` padrão | texto longe da ponta |
| Hover ou foco mudando borda ou padding | desalinha; use `outline` ou `box-shadow` |
| `<input>` | não se aplica: sem filhos |

## Verificar

No console, com as pílulas na tela (inclui nós de texto soltos):

```js
[...document.querySelectorAll('.btn')].forEach((b, i) => { const B = b.getBoundingClientRect(); b.childNodes.forEach(n => { if (n.nodeType === 3 && !n.textContent.trim()) return; const g = document.createRange(); g.selectNode(n); const R = g.getBoundingClientRect(); console.log(i, n.getAttribute?.('class') || n.nodeName, R.left - B.left, B.right - R.right, R.top - B.top, B.bottom - R.bottom); }); });
```

Passa quando o ícone tem ponta = topo = base = `(altura − ícone) / 2` e o texto fica a `--px + --corte` da ponta (~20,3 em altura 40). Testar com ícone na frente, atrás, sem ícone, só ícone e container estreito.
