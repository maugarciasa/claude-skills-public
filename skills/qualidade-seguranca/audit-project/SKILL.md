---
name: audit-project
description: Use when the user asks for a technical audit, health check or full review of a project or of the dev environment — "/audit-project", "audite este projeto", "faz uma auditoria tecnica", "revisao completa do repo", "o que esta errado aqui" — or for a scoped audit of security, architecture, database, devops, git, quality, performance or Claude Code configuration. Diagnostic only, never applies fixes.
---

# Auditoria técnica de projeto

Auditoria **somente diagnóstica**: investiga, prova com evidência, classifica,
pontua e recomenda. Não corrige, não apaga, não faz deploy.

**Princípio central:** nenhuma afirmação sem evidência verificável (arquivo:linha,
comando + saída, ou configuração citada). Sem evidência, o achado vira
"Necessita validação" ou não entra no relatório.

## Regra de ouro — só leitura

**PROIBIDO durante a auditoria**, mesmo se parecer útil ou o usuário parecer querer:

- apagar/mover/renomear arquivos; editar código, migrations ou configuração do projeto
- `git push`, `git merge`, `git rebase`, `git reset`, `git checkout`, `git clean`, `git commit`
- deploy, restart de serviço, alteração de infra ou de secrets
- escrita no banco (DDL/DML), `db push`, `migration up/down`, `execute_sql` de escrita
- `npm install/uninstall/update`, remoção de dependência, `npx <coisa> --fix`, `--write`
- qualquer comando com `-f`, `--force`, `--fix`, `--write`, `rm`, `>` sobre arquivo do projeto

**Permitido:** leitura, busca, e comandos de diagnóstico que não escrevem no projeto
(ver `references/comandos-seguros.md`). Em dúvida sobre um comando: não execute,
registre como "não verificado" e explique o que faltou.

Único arquivo que a auditoria pode criar: o relatório, e **só** no diretório de
scratchpad da sessão ou onde o usuário pedir explicitamente.

## Fluxo

```
1. Reconhecimento  → detectar stack + inventariar config (thread principal)
2. Escopo          → decidir quais áreas auditar (argumento da skill)
3. Despacho        → subagentes especializados em paralelo, um por área
4. Consolidação    → deduplicar, conferir evidências, rebaixar hipóteses
5. Relatório       → seções + notas + TOP 10 + plano por fases
```

### 1. Reconhecimento (sempre, antes de qualquer subagente)

Siga `references/reconhecimento.md`. Produza um **Bloco de Contexto** curto
(≤ 40 linhas) com: stack detectada, gerenciador de pacotes, scripts disponíveis,
presença de Docker/CI/testes/migrations, layout de pastas de 1º nível, e o que o
projeto **não** usa. Esse bloco é copiado no prompt de todo subagente — sem ele os
subagentes redescobrem a stack e desperdiçam contexto.

Se o projeto usar um serviço externo que só o thread principal alcança (MCP de banco,
`gh`, API de deploy), colete os fatos **aqui** e inclua o resultado no Bloco de
Contexto. Subagentes de auditoria não têm acesso a MCP nem a ferramentas de escrita.

### 2. Escopo

| Argumento | Áreas auditadas |
|---|---|
| _(vazio)_ | todas as 8 |
| `security` | segurança, authn/authz, secrets, dependências vulneráveis |
| `architecture` | arquitetura, módulos, acoplamento, duplicação, código morto |
| `database` | schema, migrations, índices, políticas, queries |
| `devops` | Docker, CI/CD, deploy, ambiente, observabilidade, backup |
| `git` | .gitignore, branches, commits, proteção da main, arquivos versionados |
| `quality` | tipagem, lint, testes, cobertura, build, dependências |
| `performance` | queries, render, bundle, cache, chamadas redundantes |
| `claude` | CLAUDE.md, settings, skills, agents, hooks, MCPs, permissões |

Aceite também combinações (`security database`) e sinônimos em pt-BR
("segurança", "banco", "arquitetura", "qualidade", "desempenho").

Pule uma área quando o reconhecimento provar que ela não existe (sem Docker e sem
CI → devops vira uma observação, não uma auditoria vazia). Diga que pulou e por quê.

### 3. Despacho dos subagentes

Um subagente por área, todos na **mesma mensagem** para rodarem em paralelo.
Agentes disponíveis (em `~/.claude/agents/`):

`architecture-auditor` · `security-auditor` · `database-auditor` ·
`devops-auditor` · `git-auditor` · `quality-auditor` ·
`performance-auditor` · `claude-config-auditor`

Prompt de cada subagente = 4 partes, nesta ordem:

1. `Auditoria somente-leitura de <área> em <caminho absoluto do projeto>.`
2. O Bloco de Contexto da fase 1, verbatim.
3. Foco extra que o reconhecimento revelou (ex.: "há 3 hooks no settings.json do
   projeto"; "as migrations criam 41 tabelas"). Fatos, não hipóteses.
4. `Responda no contrato de saída definido no seu prompt de sistema.`

Nunca peça a um subagente que chame outro subagente — sem delegação em cadeia.
Se um subagente falhar ou voltar vazio, registre a área como não auditada; não
invente achados no lugar dele.

**Agente não encontrado?** O registro de subagentes é carregado na abertura da
sessão e atualizado em segundo plano: um `*-auditor` recém-criado pode não estar
disponível na hora. Nesse caso não pare — despache `general-purpose` com este
prefixo antes das 4 partes acima:

```
Leia INTEGRALMENTE o arquivo ~/.claude/agents/<nome>-auditor.md e trate o
conteúdo dele como o seu prompt de sistema: papel, regras de somente-leitura,
exigência de evidência e contrato de saída. Só depois execute a tarefa abaixo.
```

Mesmo comportamento, mesma saída. Avise o usuário que, da próxima sessão em
diante, os agentes dedicados passam a ser usados direto.

### 4. Consolidação

Antes de escrever o relatório:

- **Deduplique.** O mesmo defeito visto por dois auditores vira um achado, com a
  severidade mais alta e as evidências somadas. As áreas se sobrepõem de propósito
  — é onde a duplicação nasce:

  | Sobreposição | Quem fica com o achado |
  |---|---|
  | índice ausente / N+1 | banco (performance cita e referencia) |
  | RLS e policy | banco; segurança só se houver caminho de acesso indevido |
  | segredo em arquivo versionado | git (o vazamento) + segurança (o impacto) → um achado só |
  | código morto | arquitetura (estrutural) ou qualidade (dependência) → o que citar primeiro |
  | teste ausente | qualidade; outras áreas só apontam o risco que ficou descoberto |
  | variável de ambiente | devops; segurança só se for exposição |
  | dependência vulnerável | segurança; qualidade só atraso e manutenção |
  | cache e tempo de CI | devops; performance só com medição |
- **Confira a evidência de todo achado CRÍTICO ou ALTO** você mesmo, lendo o
  arquivo/linha citado. Evidência que não confere → rebaixe para "Necessita
  validação" ou descarte. Subagente errado acontece.
- **Rebaixe hipótese.** Sem arquivo:linha, comando ou configuração citada →
  confiança Baixa e o rótulo "Necessita validação".
- **Corte preferência.** "Eu faria diferente" não é achado. Ver
  `references/classificacao.md`.
- **Corte overengineering.** Recomendação que traz tecnologia nova precisa de
  benefício concreto para o tamanho real deste projeto.

### 5. Relatório

Estrutura, rubrica de notas e regras de priorização: `references/relatorio.md`.
Escreva em pt-BR. Salve em `<scratchpad>/auditoria-<projeto>-<AAAA-MM-DD>.md` e
mostre o resumo executivo + TOP 10 na resposta. Ofereça publicar como Artifact
se o usuário quiser compartilhar.

## Anti-falso-positivo

Antes de registrar um achado, responda "sim" às três:

1. Eu li o código/config que estou criticando, ou só o nome do arquivo?
2. O comportamento que eu chamo de errado é observável (linha, saída, teste)?
3. Isso é bug/vulnerabilidade/risco — e não gosto pessoal ou convenção diferente?

Sinais de que você está inventando achado: listar "falta X" para tecnologia que o
projeto não precisa; contar como problema algo que a documentação do próprio
projeto declara como decisão deliberada; severidade ALTA sem impacto descrito;
achado sem arquivo citado.

**Diga o que está certo.** Um relatório só com críticas é um relatório enviesado.

## Arquivos desta skill

| Arquivo | Papel |
|---|---|
| `SKILL.md` | fluxo, escopo, despacho, consolidação |
| `references/reconhecimento.md` | detecção de stack e inventário de configuração |
| `references/comandos-seguros.md` | comandos permitidos e proibidos, por ecossistema |
| `references/classificacao.md` | severidade, confiança, impacto×esforço, preferência vs problema |
| `references/relatorio.md` | modelo do relatório e rubrica das notas |

Os 8 subagentes vivem em `~/.claude/agents/*-auditor.md` (globais, valem em
qualquer projeto). Para auditar uma área nova: crie o agente lá e some uma linha
na tabela de escopo acima.
