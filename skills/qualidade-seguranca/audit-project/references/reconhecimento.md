# Reconhecimento — detectar a stack antes de julgar

Objetivo: em poucos comandos, saber **o que o projeto é** para não auditá-lo
contra uma stack que ele não usa. Tudo aqui é leitura.

## 1. Superfície do repositório

```bash
ls -la                      # raiz: manifestos, Dockerfile, compose, configs
git rev-parse --show-toplevel
git log --oneline -15
git status --short
```

Windows/PowerShell equivalente: `Get-ChildItem`, `git` é o mesmo.
Se houver grafo de código (`graphify-out/`, `.serena/`, índice de LSP), use-o
antes de varrer arquivo por arquivo — e respeite hooks do projeto que exijam isso.

## 2. Manifestos → ecossistema

| Arquivo encontrado | Ecossistema | Próximo passo |
|---|---|---|
| `package.json` | Node/JS/TS | ler `scripts`, `dependencies`, `engines`, `packageManager` |
| `pnpm-lock.yaml` / `yarn.lock` / `bun.lockb` / `package-lock.json` | qual gerenciador | usar o certo nos comandos |
| `tsconfig.json` | TypeScript | ver `strict`, `noUncheckedIndexedAccess`, `paths` |
| `next.config.*` | Next.js | App Router (`app/`) vs Pages (`pages/`); headers/CSP |
| `vite.config.*` / `angular.json` / `nuxt.config.*` | Vite/Angular/Nuxt | build e alias |
| `requirements.txt` / `pyproject.toml` | Python | ver Django/FastAPI/Flask |
| `composer.json` | PHP | ver Laravel/Symfony |
| `go.mod` / `Cargo.toml` / `pom.xml` / `Gemfile` | Go/Rust/Java/Ruby | idem |
| `supabase/config.toml` ou `supabase/migrations/` | Supabase | RLS, policies, RPCs, Auth |
| `prisma/schema.prisma` / `drizzle.config.*` | ORM | migrations e tipos |
| `Dockerfile` / `docker-compose*.yml` | Docker | multi-stage, usuário, HEALTHCHECK |
| `.github/workflows/` | GitHub Actions | jobs, gates, secrets |
| `turbo.json` / `nx.json` / `pnpm-workspace.yaml` / `apps/`+`packages/` | monorepo | auditar por workspace |
| `*.tf` / `k8s/` / `helm/` | IaC | só auditar se existir de fato |

Registre também **o que não existe** — é o que evita recomendar o desnecessário.

## 3. Inventário da configuração do Claude Code

Caminhos reais desta versão (2.1.x). Nem todos existem em todo projeto:

```
Global:   ~/.claude/settings.json  ~/.claude/CLAUDE.md  ~/.claude/skills/
          ~/.claude/agents/        ~/.claude/commands/  ~/.claude/plugins/
          ~/.claude.json           (MCP de usuário; o app reescreve enquanto aberto)
Projeto:  .claude/settings.json    .claude/settings.local.json  CLAUDE.md
          .claude/skills/  .claude/agents/  .claude/commands/  .claude/hooks/
          .claude/rules/   .mcp.json  AGENTS.md  .claude/launch.json
```

Precedência efetiva: enterprise → linha de comando → `.claude/settings.local.json`
→ `.claude/settings.json` → `~/.claude/settings.json`. `settings.local.json` não
deve estar versionado.

Comandos úteis: `claude --version`, `ls -la ~/.claude`, `cat .claude/settings.json`.
Se `claude` não estiver no PATH, procure o binário (`~/.local/bin/claude.exe` no
Windows) — a ausência no PATH já é um achado INFORMATIVO.

## 4. Sinais de porte do projeto

Calibram severidade e evitam overengineering:

```bash
git log --oneline | wc -l              # idade/atividade
git shortlog -sn | head                # quantas pessoas
find src -type f | wc -l               # tamanho
```

Um app interno de 1 dev com 20 usuários não tem os mesmos requisitos de um SaaS
multi-tenant. Escreva o porte no Bloco de Contexto e use-o ao pontuar.

## 5. Bloco de Contexto (entregável desta fase)

Formato — ≤ 40 linhas, copiado verbatim no prompt de cada subagente:

```
PROJETO: <nome> — <caminho absoluto>
STACK: <linguagem/framework/versões reais lidas dos manifestos>
BANCO: <tipo + onde vivem migrations/schema, ou "nenhum">
PACOTES: <gerenciador> · scripts: <lista dos scripts relevantes>
TESTES: <runner + onde ficam, ou "nenhum">
CI/CD: <arquivos + jobs, ou "nenhum">
DOCKER/DEPLOY: <o que existe, ou "nenhum">
CLAUDE CODE: <arquivos de config encontrados, global e do projeto>
PORTE: <commits, devs, nº de arquivos, usuários se souber>
NÃO USA: <tecnologias ausentes de propósito>
CONVENÇÕES DECLARADAS: <regras do CLAUDE.md/AGENTS.md que o código deve seguir>
FATOS EXTERNOS: <o que só o thread principal coletou: MCP, gh, advisors...>
```

A linha CONVENÇÕES DECLARADAS é o que permite ao subagente checar
**aderência real** em vez de opinar sobre estilo.
