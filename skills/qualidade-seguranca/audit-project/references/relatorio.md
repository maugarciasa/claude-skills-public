# Relatório de auditoria — estrutura e notas

Escreva em pt-BR, direto, sem adjetivo vazio. Toda seção que não se aplica ao
projeto aparece com uma linha explicando por que não se aplica — nunca some.

## Estrutura

```
# AUDITORIA TÉCNICA — <projeto> — <AAAA-MM-DD>

1.  Resumo executivo        situação geral, pontos fortes, maiores riscos, maturidade
2.  Stack detectada         tecnologias reais, com versões
3.  Arquitetura encontrada  como o sistema funciona de fato (não como deveria)
4.  Pontos fortes           decisões bem implementadas, com evidência
5.  Problemas críticos      severidade · confiança · evidência · impacto · recomendação
6.  Problemas altos         mesmo formato
7.  Problemas médios        mesmo formato
8.  Problemas baixos        mesmo formato (pode agrupar em lista compacta)
9.  Claude Code             config, CLAUDE.md, skills, agents, hooks, MCPs, permissões
10. Segurança               resumo dedicado
11. Banco                   resumo dedicado
12. Git e CI/CD             resumo dedicado
13. Docker e deploy         resumo dedicado
14. Performance             resumo dedicado
15. Testes                  o que existe · o que falta · riscos · prioridade
16. Dívida técnica          a mais relevante, ordenada por custo de carregar
17. Arquivos desnecessários ou suspeitos   só com evidência; NÃO apagar nada
18. Notas                   tabela por categoria + nota geral
19. TOP 10 prioridades      impacto × risco × esforço
20. Quick wins              baixo risco, baixo esforço, bom impacto
21. Melhorias estruturais   mudanças grandes que precisam de planejamento
22. Plano recomendado       Fase 1 urgente · 2 segurança/estabilidade · 3 qualidade
                            · 4 performance · 5 evolução arquitetural
```

## Formato de um achado

```
### [ALTO][Confiança: Alta] Título curto e específico
- **Evidência:** `src/modules/x/actions.ts:42-58` — a função grava sem chamar `pode()`,
  ao contrário das outras 11 actions do módulo.
- **Impacto:** operador sem permissão de escrita consegue alterar o registro pela UI.
- **Tipo:** vulnerabilidade
- **Recomendação:** aplicar a mesma sequência das demais actions do módulo.
- **Impacto × Esforço:** Alto × Baixo
```

Achado de confiança Baixa começa com `Necessita validação:` e traz a linha
`- **Como confirmar:** <verificação exata>`.

## Notas (0–100)

Categorias: Arquitetura · Segurança · Banco de dados · Qualidade de código ·
Testes · Performance · Git · CI/CD · Deploy/DevOps · Documentação ·
Configuração do Claude Code · Experiência de desenvolvimento.

Método — parta de 100 e **desconte por achado**, nunca chute:

| Achado na categoria | Desconto |
|---|---|
| CRÍTICO | −25 a −40 |
| ALTO | −10 a −20 |
| MÉDIO | −4 a −8 |
| BAIXO | −1 a −3 |
| INFORMATIVO | 0 |

Ajustes: some de volta até +10 por prática comprovadamente forte na categoria
(ex.: RLS testada por asserções versionadas). Achado de confiança Baixa desconta
metade. Piso 0, teto 100.

Categoria que não se aplica ao projeto **não recebe nota** — escreva `n/a` e
explique; nota inventada distorce a média.

Cada nota vem com uma linha: `Nota X/100 — reduziram: <os 2-3 fatores principais>`.

**NOTA GERAL** = média das categorias aplicáveis, com peso 2 em Segurança e Banco
quando o sistema guarda dados de terceiros ou dinheiro. Declare o cálculo usado.

## TOP 10 e plano

TOP 10 = ordenação por `impacto × risco ÷ esforço`. Cada item em uma linha:
`<n>. <ação> — <por quê em ≤12 palavras> (<severidade>, esforço <nível>)`.

O plano por fases distribui os mesmos itens; não invente tarefas novas ali. Fase 1
só recebe CRÍTICO e ALTO com esforço baixo/médio. Se não houver CRÍTICO, diga isso
em vez de preencher a fase.

## Tom

- Diga o que está correto, com evidência, na seção 4 — e não a esvazie.
- Nada de "há problemas de segurança". Sempre qual, onde, por quê.
- Nenhuma correção aplicada. A auditoria termina em recomendação; quem decide é
  o usuário.
