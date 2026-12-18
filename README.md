# Skills do Claude Code

Coleção de skills para o [Claude Code](https://claude.com/claude-code), organizada por área. Cada skill é uma pasta com um `SKILL.md`: o Claude carrega a skill sozinho quando a descrição dela combina com o que você pede. Você não precisa chamar nada à mão.

## O que você precisa

- Claude Code instalado.
- Node.js 18.17 ou mais novo, para o instalador (confira com `node -v`).
- Git, para baixar o repositório.

## Instalar

```bash
git clone https://github.com/maugarciasa/claude-skills-public.git
cd claude-skills-public
node scripts/instalar.mjs
```

No Windows, também vale o PowerShell: `.\scripts\instalar.ps1`.

O instalador liga cada skill em `~/.claude/skills`, que é a pasta que o Claude Code lê. Por padrão ele cria um atalho (junction no Windows, symlink no Mac e no Linux), então **não apague a pasta clonada**. Se preferir copiar, use `--copiar`.

Escolha o que instalar:

```bash
node scripts/instalar.mjs --categoria frontend,metodo    # só estas categorias
node scripts/instalar.mjs --skill shadcn,webapp-testing  # só estas skills
node scripts/instalar.mjs --copiar                       # copia em vez de ligar
```

Depois de instalar, reinicie o Claude Code.

## Atualizar e remover

- Atualizar: `git pull` dentro da pasta clonada. Se você instalou com atalho, nada mais é preciso; se copiou, rode o instalador de novo com `--copiar`.
- Remover: apague só os atalhos ou pastas com o nome da skill dentro de `~/.claude/skills`. A pasta clonada pode ficar ou sair.

## Antes de usar

- **Chave de serviço externo:** `heygen-avatar` e `heygen-video` pedem conta e chave de API da HeyGen. `media-use` usa provedores pagos e gratuitos; a configuração está em `skills/video-audio/media-use/references/setup-providers.md`.
- **Licença de uso comercial:** as skills `remotion-*` seguem o Remotion, que pode exigir licença paga para uso em empresa (veja `remotion-license`).
- **Licença própria:** `editor-video` traz um `LICENSE.md` com todos os direitos reservados. Leia antes de reaproveitar o código.
- **Ferramentas locais:** `graphify` e `agent-desktop` instalam ou pedem ferramentas no computador.

## Créditos e licenças

As licenças de terceiros estão em [NOTICE.md](NOTICE.md).

## Estrutura

```
skills/<categoria>/<skill>/SKILL.md   uma pasta por skill, agrupada por categoria
scripts/instalar.mjs                  liga ou copia as skills em ~/.claude/skills (Windows, macOS e Linux)
scripts/instalar.ps1                  o mesmo, em PowerShell
scripts/catalogo.mjs                  valida as skills e gera o catálogo abaixo
```

## Catálogo

<!-- catalogo:inicio -->
121 skills em 9 categorias.

### Método de trabalho (30)

Planejar, depurar, testar, revisar e entregar. Inclui o ciclo obra/superpowers e utilitários de engenharia.

| Skill | O que faz |
|---|---|
| [brainstorming](skills/metodo/brainstorming) | You MUST use this before any creative work - creating features, building components, adding functionality, modifying behavior, or planning anything new, in software or… |
| [codebase-design](skills/metodo/codebase-design) | Shared vocabulary for designing deep modules. |
| [diagnosing-superpowers](skills/metodo/diagnosing-superpowers) | Use when a superpowers session went wrong and your human partner wants to know why — repeated work, ignored plans, stumbles, poor results, a skill that didn't fire, "i… |
| [dispatching-parallel-agents](skills/metodo/dispatching-parallel-agents) | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies |
| [domain-modeling](skills/metodo/domain-modeling) | Build and sharpen a project's domain model. |
| [executing-plans](skills/metodo/executing-plans) | Use when executing an implementation plan in the current session as the implementer yourself — your human partner chose inline execution, or no subagent tool is available |
| [find-skills](skills/metodo/find-skills) | Helps users discover and install agent skills. |
| [finishing-a-development-branch](skills/metodo/finishing-a-development-branch) | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work |
| [git-guardrails-claude-code](skills/metodo/git-guardrails-claude-code) | Set up Claude Code hooks to block dangerous git commands (push, reset --hard, clean, branch -D, etc.) before they execute. |
| [grilling](skills/metodo/grilling) | Grill the user relentlessly about a plan, decision, or idea. |
| [improve-codebase-architecture](skills/metodo/improve-codebase-architecture) | Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill through whichever one you pick. |
| [investigate-first](skills/metodo/investigate-first) | Diagnose ambiguous failures before editing. |
| [karpathy-guidelines](skills/metodo/karpathy-guidelines) | Behavioral guidelines to reduce common LLM coding mistakes. |
| [lean-build](skills/metodo/lean-build) | Build feature work with high overbuilding risk. |
| [migration](skills/metodo/migration) | Implement reversible compatibility-safe transitions. |
| [prototype](skills/metodo/prototype) | Build multiple genuinely different versions of a UI piece you describe, rendered behind a visual picker so you can flip through them live and promote the one that feel… |
| [receiving-code-review](skills/metodo/receiving-code-review) | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable - requires technical rigor a… |
| [requesting-code-review](skills/metodo/requesting-code-review) | Use when completing tasks, implementing major features, or before merging to verify work meets requirements |
| [safe-refactor](skills/metodo/safe-refactor) | Restructure code while preserving behavior. |
| [subagent-driven-development](skills/metodo/subagent-driven-development) | Use when executing implementation plans with independent tasks in the current session |
| [surgical-patch](skills/metodo/surgical-patch) | Fix bugs and small behavior changes at the narrowest responsible layer. |
| [systematic-debugging](skills/metodo/systematic-debugging) | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes |
| [test-driven-development](skills/metodo/test-driven-development) | Use when implementing any feature or bugfix, before writing implementation code |
| [untangle-codebase](skills/metodo/untangle-codebase) | Untangle a codebase one area per pass, so agents working in it read less per change, break less without noticing, and debug faster. |
| [using-git-worktrees](skills/metodo/using-git-worktrees) | Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated workspace exists via native t… |
| [using-superpowers](skills/metodo/using-superpowers) | Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY response including clarifying questions |
| [verification-before-completion](skills/metodo/verification-before-completion) | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before ma… |
| [verify-and-stop](skills/metodo/verify-and-stop) | Prove existing work meets acceptance conditions without expanding scope. |
| [writing-plans](skills/metodo/writing-plans) | Use when you have a spec or requirements for a multi-step task, before touching code |
| [writing-skills](skills/metodo/writing-skills) | Use when creating new skills, editing existing skills, or verifying skills work before deployment |

### Estilo de resposta (25)

Modos que mudam como o agente escreve: caveman, ponytail e anti-"cara de IA".

| Skill | O que faz |
|---|---|
| [cavecrew](skills/estilo-resposta/cavecrew) | When to delegate to `cavecrew-investigator` (locate code), `cavecrew-builder` (1-2 file edit) or `cavecrew-reviewer` (diff review) instead of working inline or using `… |
| [caveman](skills/estilo-resposta/caveman) | Terse caveman voice: answer first, fluff gone, every technical fact kept. |
| [caveman-commit](skills/estilo-resposta/caveman-commit) | Write a Conventional Commits message compressed to intent only. |
| [caveman-compress](skills/estilo-resposta/caveman-compress) | Compress a memory file such as CLAUDE.md or a todo list into caveman format to save input tokens, keeping a readable backup. |
| [caveman-discover](skills/estilo-resposta/caveman-discover) | Find and label every LLM workflow in the repository so Caveman Cloud groups spend by workflow instead of one bucket. |
| [caveman-evidence-review](skills/estilo-resposta/caveman-evidence-review) | Read-only review of Caveman Cloud evidence: cost, Cave Score, workflows, traces, latency, errors, routing, savings. |
| [caveman-explore](skills/estilo-resposta/caveman-explore) | Read-only repository explorer for cold-start orientation, broad cross-file localization, or when a direct search failed. |
| [caveman-help](skills/estilo-resposta/caveman-help) | Quick-reference card for the three caveman skills and their commands. |
| [caveman-learn](skills/estilo-resposta/caveman-learn) | Act on a Caveman learn report - review the ranked token sinks, apply cost-lowering fixes with per-edit consent, and report what those fixes returned. |
| [caveman-manage](skills/estilo-resposta/caveman-manage) | Inspect Caveman Cloud's experiment lifecycle and block unsafe execution. |
| [caveman-optimize](skills/estilo-resposta/caveman-optimize) | Turn a Caveman optimization observation into an operator-chosen candidate with a paired baseline evaluation. |
| [caveman-review](skills/estilo-resposta/caveman-review) | Compressed code review - one line per finding with location, problem and fix. |
| [caveman-setup](skills/estilo-resposta/caveman-setup) | Wire a repository through the Caveman Cloud gateway so every LLM request is measured, with no behavior change. |
| [caveman-stats](skills/estilo-resposta/caveman-stats) | Show recorded output and cache-read token usage and mode attribution for the current Claude Code session, or locate the host's native usage report. |
| [i-have-adhd](skills/estilo-resposta/i-have-adhd) | Shape output for a reader with ADHD: lead with the next action, number multi-step work, restate state across turns, suppress tangents, give specific time estimates, ma… |
| [no-ai-slop](skills/estilo-resposta/no-ai-slop) | Edit drafts into sharper, more human writing while preserving the writer's personal voice, or detect AI-slop patterns without rewriting. |
| [opus.fable](skills/estilo-resposta/opus.fable) | Método para planejar e executar tarefa de várias etapas (implementar, corrigir, investigar, refatorar, auditar). |
| [padrao-ia-not](skills/estilo-resposta/padrao-ia-not) | Redige texto humanizado, sem os padrões de escrita de IA catalogados pela Wikipédia (Signs of AI writing). |
| [ponytail](skills/estilo-resposta/ponytail) | Lazy senior dev mode: the smallest change that fully solves the task, and a reply a busy human understands in one read. |
| [ponytail-audit](skills/estilo-resposta/ponytail-audit) | Quality audit of a whole repo: bugs, security holes, what breaks under real load, risky code without tests, slow paths, and what to delete, merge or split. |
| [ponytail-debt](skills/estilo-resposta/ponytail-debt) | List every `shortcut:` comment (and older `ponytail:` ones) as a debt ledger. |
| [ponytail-gain](skills/estilo-resposta/ponytail-gain) | Show ponytail's measured savings (code, cost, speed) from the benchmark. |
| [ponytail-help](skills/estilo-resposta/ponytail-help) | Quick reference for ponytail levels, skills and commands. |
| [ponytail-review](skills/estilo-resposta/ponytail-review) | Quality review of a change: is the logic right, is it safe, does it hold under real load, is risky code tested, is it fast enough, and is every line needed. |
| [unslop](skills/estilo-resposta/unslop) | Turns vibecoded, AI-looking UI into a designed interface with its own character. |

### Frontend e design (21)

Interface, design, acessibilidade, React/Next e mobile.

| Skill | O que faz |
|---|---|
| [alinhamento-optico-pill](skills/frontend/alinhamento-optico-pill) | Use when building or reviewing pill-shaped buttons, chips, badges or tags with icon and text (CSS border-radius 999px, Tailwind rounded-full, round icon-only buttons),… |
| [apple-design](skills/frontend/apple-design) | Apple's approach to interface design and fluid, physical motion, translated for the web. |
| [ask-sonner](skills/frontend/ask-sonner) | Guide to Sonner, the React toast library — install and wire up the Toaster, pick the right toast() call, promise and loading toasts, updating, dismissing and persistin… |
| [break-ui](skills/frontend/break-ui) | Try to break a piece of UI by feeding it worst-case data — long names, unbreakable emails, one-letter names, missing fields, huge counts, zero items, long labels, non-… |
| [design-taste-frontend](skills/frontend/design-taste-frontend) | tasteskill 2.5.1, the anti-slop frontend skill. |
| [emil-design-eng](skills/frontend/emil-design-eng) | Emil Kowalski's design-engineering philosophy for UI polish, component design, animation decisions, and the invisible details that make software feel great. |
| [fixing-accessibility](skills/frontend/fixing-accessibility) | Audit and fix HTML accessibility issues including ARIA labels, keyboard navigation, focus management, color contrast, and form errors. |
| [frontend-design](skills/frontend/frontend-design) | Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one. |
| [i18next-localization](skills/frontend/i18next-localization) | Takes an app from hardcoded strings to a localized, continuously translated one with i18next (Locize optional): stack detection, config, wrapping strings in t(), key e… |
| [impeccable](skills/frontend/impeccable) | Use when the user wants to design, redesign, shape, critique, audit, polish, simplify, harden, animate, or otherwise improve a frontend interface: websites, landing pa… |
| [mobile-native](skills/frontend/mobile-native) | Make a web app feel native on a phone — the small CSS and meta-tag fixes that separate "a website in a browser" from something that feels installed. |
| [modern-web-guidance](skills/frontend/modern-web-guidance) | Search tool for modern web development best practices. |
| [pick-ui-library](skills/frontend/pick-ui-library) | Pick the library for a frontend task from a curated list — primitives, toasts, drawers, command menus, OTP, numbers, charts, virtualization, drag and drop, state, styl… |
| [shadcn](skills/frontend/shadcn) | Manages shadcn components and projects — adding, searching, fixing, debugging, styling, and composing UI, including chat interfaces. |
| [site-cinematografico](skills/frontend/site-cinematografico) | Cria sites cinematográficos de rolagem para apresentar produto, serviço, marca ou evento: vídeo gerado por IA vira sequência de quadros num canvas que anda com a rolag… |
| [ui-ux-pro-max](skills/frontend/ui-ux-pro-max) | UI/UX design intelligence for web, mobile, and desktop. |
| [vercel-composition-patterns](skills/frontend/vercel-composition-patterns) | React composition patterns that scale. |
| [vercel-react-best-practices](skills/frontend/vercel-react-best-practices) | React and Next.js performance optimization guidelines from Vercel Engineering. |
| [web-design-guidelines](skills/frontend/web-design-guidelines) | Review UI code for Web Interface Guidelines compliance. |
| [web-quality-audit](skills/frontend/web-quality-audit) | Run an evidence-led web quality audit covering performance, accessibility, SEO, best practices, and agentic browsing. |
| [write-swift](skills/frontend/write-swift) | How to write modern Swift well — modeling with value types, Swift 6 data-race safety and approachable concurrency (@concurrent, main-actor-by-default, actors, task gro… |

### Animação de interface (6)

Vocabulário, auditoria e criação de animações de UI.

| Skill | O que faz |
|---|---|
| [animate](skills/animacao/animate) | Build an animation from scratch, making the decisions in the order that determines whether it feels right — should it animate at all, what purpose, which tool, which p… |
| [animate-expo](skills/animacao/animate-expo) | Build animations in React Native and Expo, making the decisions in the order that determines whether they feel right — should it animate, which thread it runs on, whic… |
| [animation-vocabulary](skills/animacao/animation-vocabulary) | Reverse-lookup glossary that turns a vague description of a web animation or motion effect into its exact term ("the bouncy thing when a popover opens" → Pop in; "the… |
| [find-animation-opportunities](skills/animacao/find-animation-opportunities) | Search a codebase or UI for places that don't animate but should, and reject everything that shouldn't. |
| [improve-animations](skills/animacao/improve-animations) | Survey a codebase's animation and motion code as a senior motion advisor, then produce a prioritized audit and self-contained implementation plans for other agents (or… |
| [review-animations](skills/animacao/review-animations) | Reviews animation and motion code against a high craft bar derived from Emil Kowalski's design engineering philosophy. |

### Vídeo e áudio (27)

Remotion, Hyperframes, edição, legenda, efeitos sonoros, voz e avatar.

| Skill | O que faz |
|---|---|
| [brag](skills/video-audio/brag) | Turn the current project website into a short, polished, shareable launch video using Hyperframes. |
| [earshot](skills/video-audio/earshot) | Make sounds with earshot whenever a product, game, page, animation or film needs a sound and no recording is at hand - interface sounds (taps, toggles, hovers, typing,… |
| [editor-video](skills/video-audio/editor-video) | Edita vídeos falados (anúncio, Reels, TikTok, VSL, aula) no HyperFrames, com qualidade de agência: corta silêncio, erros e respiros, legenda, lettering, animações e tr… |
| [heygen-avatar](skills/video-audio/heygen-avatar) | Create a persistent HeyGen avatar — a reusable face + voice identity for the agent, the user, or any named character — rendered with HeyGen Avatar 6, the newest avatar… |
| [heygen-video](skills/video-audio/heygen-video) | Generate HeyGen presenter videos via the v3 Video Agent pipeline — handles Frame Check (aspect ratio correction), prompt engineering, avatar resolution, and voice sele… |
| [hyperframes](skills/video-audio/hyperframes) | Read first to make, edit, animate or render any video with HyperFrames (HTML rendered to video), including launch films, explainers, music videos, charts, maps, vertic… |
| [hyperframes-cli](skills/video-audio/hyperframes-cli) | HyperFrames CLI - scaffold, check frames, edit timelines, preview, render, share and project history; read JSON and recover from failures. |
| [hyperframes-registry](skills/video-audio/hyperframes-registry) | About 450 ready-made HyperFrames blocks and components installed as editable source - transitions, overlays, titles, kinetic type, captions, charts, map overlays, 3D,… |
| [media-use](skills/video-audio/media-use) | Get or make any media for a HyperFrames video - music, sound effects, images, icons, logos, voiceover, avatar and generated video, transcripts, cutouts, colour grades… |
| [prompt-motion-graphics](skills/video-audio/prompt-motion-graphics) | Monta, em português, o PROMPT pronto para gerar um vídeo de motion graphics feito com código (HTML + canvas + window.seek, trilha e efeitos sonoros em código) para o c… |
| [real-sfx](skills/video-audio/real-sfx) | Sound design for motion videos with REAL recorded sounds from the user's own libraries and UI cues from uisfx, never synthesized. |
| [real-sound](skills/video-audio/real-sound) | Build premium, realistic soundtracks for code-made videos and animations from real licensed recordings - launch films, product and feature videos, UI walkthroughs, log… |
| [remotion-best-practices](skills/video-audio/remotion-best-practices) | Router for all Remotion skills |
| [remotion-captions](skills/video-audio/remotion-captions) | Transcribing, displaying and animating captions |
| [remotion-create](skills/video-audio/remotion-create) | Create a new Remotion video |
| [remotion-docs](skills/video-audio/remotion-docs) | Search Remotion documentation |
| [remotion-elements](skills/video-audio/remotion-elements) | Installs Elements, reusable video components such as titles, backgrounds, charts and caption styles, into a Remotion project with `npx remotion elements use`. |
| [remotion-interactivity](skills/video-audio/remotion-interactivity) | Structures Remotion markup so layers, timing and styles are editable in Remotion Studio. |
| [remotion-license](skills/video-audio/remotion-license) | Answer Remotion licensing questions, create a project for checkout, open checkout for a configured license, and manage project members and invitations. |
| [remotion-maps](skills/video-audio/remotion-maps) | Remotion Map animation knowledge |
| [remotion-markup](skills/video-audio/remotion-markup) | Content, animation and effects best practices |
| [remotion-multimedia](skills/video-audio/remotion-multimedia) | Interacting with Mediabunny |
| [remotion-render](skills/video-audio/remotion-render) | Export a Remotion video, still image, or editable OpenTimelineIO timeline |
| [remotion-saas](skills/video-audio/remotion-saas) | Build an app with Remotion |
| [remotion-studio](skills/video-audio/remotion-studio) | Preview a Remotion video |
| [remotion-upgrade](skills/video-audio/remotion-upgrade) | Upgrade Remotion, and related packages |
| [video](skills/video-audio/video) | When the user wants to create video with AI tools or code, or asks which approach to use (screen recording, AI avatar, generated, or templated) or how to make videos r… |

### Conteúdo (1)

Escrita de copy para páginas e anúncios.

| Skill | O que faz |
|---|---|
| [copywriting](skills/conteudo/copywriting) | When the user wants to write or rewrite page copy (homepage, landing, pricing, feature), or asks which headline, promise, or message to lead with. |

### Qualidade e segurança (7)

Auditorias, testes E2E e revisão de segurança.

| Skill | O que faz |
|---|---|
| [audit-project](skills/qualidade-seguranca/audit-project) | Use when the user asks for a technical audit, health check or full review of a project or of the dev environment — "/audit-project", "audite este projeto", "faz uma au… |
| [audit-website](skills/qualidade-seguranca/audit-website) | Audit a website with the squirrelscan CLI or the hosted squirrelscan MCP server and fix the findings in code. |
| [playwright-best-practices](skills/qualidade-seguranca/playwright-best-practices) | Use when writing Playwright tests, fixing flaky tests, debugging failures, implementing Page Object Model, configuring CI/CD, optimizing performance, mocking APIs, han… |
| [prune-tests](skills/qualidade-seguranca/prune-tests) | Prune tests that guard no behavior. |
| [security-audit](skills/qualidade-seguranca/security-audit) | Security guidance and vulnerability review for codebases, APIs, services, CLI tools, libraries, and daemons. |
| [semgrep](skills/qualidade-seguranca/semgrep) | Runs a Semgrep security scan over a codebase: detects languages, selects rulesets, presents the plan for explicit approval, then runs every approved ruleset through sc… |
| [webapp-testing](skills/qualidade-seguranca/webapp-testing) | Toolkit for interacting with and testing local web applications using Playwright. |

### Automação (3)

Navegador, desktop e grafo de conhecimento.

| Skill | O que faz |
|---|---|
| [agent-browser](skills/automacao/agent-browser) | Browser automation CLI for AI agents. |
| [agent-desktop](skills/automacao/agent-desktop) | Operate desktop apps on macOS, Windows, and Linux through native accessibility trees with agent-desktop. |
| [graphify](skills/automacao/graphify) | Use for any question about a codebase, its architecture, file relationships, or project content — especially when graphify-out/ exists, where the existing graph should… |

### Banco e backend (1)

Postgres e Supabase.

| Skill | O que faz |
|---|---|
| [supabase-postgres-best-practices](skills/banco-backend/supabase-postgres-best-practices) | Postgres best practices maintained by Supabase, for Postgres running anywhere. |
<!-- catalogo:fim -->

## Para quem mantém

- Uma pasta por skill, com o mesmo nome do campo `name:` do `SKILL.md`.
- Skill nova entra em `skills/<categoria>/<nome>/`. Categoria nova exige uma linha em `CATEGORIAS` no `scripts/catalogo.mjs`.
- Depois de mudar qualquer skill: `node scripts/catalogo.mjs` (regera o catálogo) e `node scripts/catalogo.mjs --check` (valida).
