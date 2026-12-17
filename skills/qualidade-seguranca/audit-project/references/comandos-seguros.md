# Comandos de auditoria — permitidos e proibidos

Regra: um comando só é permitido se, executado agora, **não altera** arquivos do
projeto, o repositório remoto, o banco, os pacotes instalados ou a produção.

## Sempre permitido

**Git (leitura)**
```bash
git status --short
git log --oneline -30
git log --format='%h %an %ad %s' -20
git branch -a --format='%(refname:short) %(upstream:track)'
git diff --stat HEAD~5..HEAD
git ls-files | wc -l
git check-ignore -v <caminho>
git count-objects -vH
git ls-files -s | sort -k4 | head          # arquivos versionados
git log --all --diff-filter=A --name-only --pretty=format: | sort -u | grep -Ei '\.(env|pem|key|p12|pfx)$'
```

**Node/JS**
```bash
npm run            # lista scripts sem executar
npm ls --depth=0
npm outdated
npm audit --json
npx tsc --noEmit
npx eslint . --max-warnings=0        # sem --fix
npx prettier --check .               # sem --write
```
Testes e build: permitidos **se** o projeto os documenta como seguros. Antes de
rodar, confira que nenhum teste toca produção (specs E2E contra ambiente real
criam e apagam dados — nesse caso **não rode**, leia os specs).

**Python** `pip list --outdated`, `ruff check .`, `mypy .`, `pytest --collect-only`
**PHP** `composer outdated`, `composer audit`, `phpstan analyse`
**Go** `go vet ./...`, `go list -m -u all`
**Docker** `docker build .` (custa tempo; só se o CI já faz isso), `docker images`,
`docker inspect`, `docker compose config` — **nunca** `up`, `down`, `prune`, `rm`.
**GitHub** `gh repo view`, `gh run list`, `gh pr list`, `gh api repos/<o>/<r>/branches/<b>/protection`
**Supabase/SQL** leitura de `supabase/migrations/*.sql`; MCP `list_tables`,
`list_migrations`, `get_advisors`, `query_logs`, `generate_typescript_types`.

## Nunca

```
rm  mv  rmdir  del  Remove-Item          → qualquer remoção
git push / merge / rebase / reset / checkout / clean / commit / stash
npm install / uninstall / update / ci    → mexe em node_modules e no lockfile
*  --fix   * --write   * -f   * --force
db push · migration up/down · execute_sql de escrita · apply_migration
deploy · restart · systemctl · docker compose up/down · kubectl apply
edição de .env, de secrets, ou de qualquer settings do usuário
```

## Precisa de autorização explícita do usuário, caso a caso

- `npm test` / `npm run build` em projeto que não documenta se são seguros
- `docker build` (minutos de CPU)
- qualquer teste E2E
- comandos que consultam serviço pago por uso

Peça, explique o custo, espere a resposta. Sem resposta, registre "não verificado".

## Higiene de saída

Nunca imprima valor de variável de ambiente, token, chave ou string de conexão —
nem em citação de evidência. Cite o **nome** da variável e o arquivo onde aparece.
Ao provar que um segredo vazou, cite o caminho e o tipo, jamais o valor.
