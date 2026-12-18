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
| [brainstorming](skills/metodo/brainstorming) | Use antes de qualquer trabalho criativo: criar funcionalidades ou componentes, mudar comportamento ou planejar algo novo. |
| [codebase-design](skills/metodo/codebase-design) | Vocabulário comum para desenhar módulos profundos. |
| [diagnosing-superpowers](skills/metodo/diagnosing-superpowers) | Use quando uma sessão de superpowers deu errado e você quer entender o motivo: trabalho repetido, planos ignorados, tropeços ou skill que não disparou. |
| [dispatching-parallel-agents](skills/metodo/dispatching-parallel-agents) | Use ao ter 2 ou mais tarefas independentes, que podem ser feitas sem estado compartilhado nem dependência sequencial. |
| [domain-modeling](skills/metodo/domain-modeling) | Constrói e afina o modelo de domínio de um projeto. |
| [executing-plans](skills/metodo/executing-plans) | Use para executar um plano de implementação na própria sessão, quando não há ferramenta de subagente ou a execução deve ser em linha. |
| [find-skills](skills/metodo/find-skills) | Ajuda a descobrir e instalar skills de agente. |
| [finishing-a-development-branch](skills/metodo/finishing-a-development-branch) | Use quando a implementação estiver pronta, os testes passarem e você precisar decidir como integrar o trabalho. |
| [git-guardrails-claude-code](skills/metodo/git-guardrails-claude-code) | Configura hooks do Claude Code que bloqueiam comandos git perigosos (push, reset --hard, clean, branch -D etc.) antes de executarem. |
| [grilling](skills/metodo/grilling) | Interroga o usuário até o fim sobre um plano, decisão ou ideia. |
| [improve-codebase-architecture](skills/metodo/improve-codebase-architecture) | Procura no código oportunidades de aprofundar módulos, mostra um relatório HTML e depois interroga sobre a escolhida. |
| [investigate-first](skills/metodo/investigate-first) | Diagnostica falhas ambíguas antes de editar qualquer coisa. |
| [karpathy-guidelines](skills/metodo/karpathy-guidelines) | Diretrizes de comportamento para reduzir erros comuns de LLM ao escrever código. |
| [lean-build](skills/metodo/lean-build) | Constrói funcionalidades com alto risco de superengenharia, mantendo o escopo enxuto. |
| [migration](skills/metodo/migration) | Implementa transições reversíveis e seguras para compatibilidade. |
| [prototype](skills/metodo/prototype) | Cria várias versões realmente diferentes de uma peça de UI, num seletor visual para comparar ao vivo e escolher uma. |
| [receiving-code-review](skills/metodo/receiving-code-review) | Use ao receber revisão de código, antes de aplicar sugestões, sobretudo se o feedback parecer confuso ou tecnicamente questionável. |
| [requesting-code-review](skills/metodo/requesting-code-review) | Use ao concluir tarefas ou funcionalidades grandes, ou antes de mesclar, para checar se o trabalho atende aos requisitos. |
| [safe-refactor](skills/metodo/safe-refactor) | Reestrutura código preservando o comportamento. |
| [subagent-driven-development](skills/metodo/subagent-driven-development) | Use para executar planos de implementação com tarefas independentes, delegando a subagentes na sessão atual. |
| [surgical-patch](skills/metodo/surgical-patch) | Corrige bugs e pequenas mudanças de comportamento na camada mais estreita responsável. |
| [systematic-debugging](skills/metodo/systematic-debugging) | Use diante de qualquer bug, falha de teste ou comportamento inesperado, antes de propor correções. |
| [test-driven-development](skills/metodo/test-driven-development) | Use ao implementar funcionalidade ou correção, antes de escrever o código. |
| [untangle-codebase](skills/metodo/untangle-codebase) | Desembaraça o código uma área por vez, para que os agentes leiam menos, quebrem menos e depurem mais rápido. |
| [using-git-worktrees](skills/metodo/using-git-worktrees) | Use ao começar um trabalho que precisa de espaço isolado, ou antes de executar planos; garante um workspace isolado com git worktrees. |
| [using-superpowers](skills/metodo/using-superpowers) | Use ao começar qualquer conversa: ensina a encontrar e usar as skills, com invocação antes de qualquer resposta. |
| [verification-before-completion](skills/metodo/verification-before-completion) | Use antes de dizer que o trabalho está pronto, corrigido ou passando, ou antes de commit e PR: rode a verificação e confirme a saída. |
| [verify-and-stop](skills/metodo/verify-and-stop) | Comprova que o trabalho existente atende às condições de aceitação, sem ampliar o escopo. |
| [writing-plans](skills/metodo/writing-plans) | Use quando houver uma especificação para uma tarefa com várias etapas, antes de mexer no código. |
| [writing-skills](skills/metodo/writing-skills) | Use ao criar, editar ou validar skills antes de publicar. |

### Estilo de resposta (25)

Modos que mudam como o agente escreve: caveman, ponytail e anti-"cara de IA".

| Skill | O que faz |
|---|---|
| [cavecrew](skills/estilo-resposta/cavecrew) | Delega investigação, edição pequena ou revisão de diff aos subagentes cavecrew, em vez de fazer na linha. |
| [caveman](skills/estilo-resposta/caveman) | Voz caveman: resposta primeiro, sem enrolação, com todos os fatos técnicos. |
| [caveman-commit](skills/estilo-resposta/caveman-commit) | Escreve mensagem de commit no padrão Conventional Commits, comprimida ao essencial. |
| [caveman-compress](skills/estilo-resposta/caveman-compress) | Comprime um arquivo de memória, como CLAUDE.md ou uma lista de tarefas, no formato caveman para economizar tokens, mantendo um backup legível. |
| [caveman-discover](skills/estilo-resposta/caveman-discover) | Encontra e rotula todos os fluxos de LLM do repositório, para o Caveman Cloud agrupar o gasto por fluxo. |
| [caveman-evidence-review](skills/estilo-resposta/caveman-evidence-review) | Revisão somente leitura das evidências do Caveman Cloud: custo, Cave Score, fluxos, traços, latência, erros e economia. |
| [caveman-explore](skills/estilo-resposta/caveman-explore) | Explorador somente leitura do repositório, para se localizar no começo ou quando uma busca direta falhou. |
| [caveman-help](skills/estilo-resposta/caveman-help) | Cartão de referência rápida dos três skills caveman e seus comandos. |
| [caveman-learn](skills/estilo-resposta/caveman-learn) | Age sobre um relatório de aprendizado do Caveman: revisa os maiores gastos de tokens e aplica correções que reduzem custo, pedindo consentimento a cada edição. |
| [caveman-manage](skills/estilo-resposta/caveman-manage) | Inspeciona o ciclo de vida dos experimentos do Caveman Cloud e bloqueia execuções inseguras. |
| [caveman-optimize](skills/estilo-resposta/caveman-optimize) | Transforma uma observação de otimização do Caveman em um candidato escolhido pelo operador, com avaliação de linha de base pareada. |
| [caveman-review](skills/estilo-resposta/caveman-review) | Revisão de código comprimida: uma linha por achado, com local, problema e correção. |
| [caveman-setup](skills/estilo-resposta/caveman-setup) | Liga um repositório ao gateway do Caveman Cloud, para medir cada requisição de LLM sem mudar o comportamento. |
| [caveman-stats](skills/estilo-resposta/caveman-stats) | Mostra o uso de tokens de saída e de cache da sessão atual do Claude Code, ou localiza o relatório nativo de uso. |
| [i-have-adhd](skills/estilo-resposta/i-have-adhd) | Formata a resposta para quem tem TDAH: começa pela próxima ação, numera etapas, repete o estado entre turnos e evita desvios. |
| [no-ai-slop](skills/estilo-resposta/no-ai-slop) | Edita rascunhos deixando a escrita mais clara e humana, mantendo a voz da pessoa, ou só aponta padrões de texto de IA. |
| [opus.fable](skills/estilo-resposta/opus.fable) | Método para planejar e executar tarefas de várias etapas (implementar, corrigir, investigar, refatorar, auditar). |
| [padrao-ia-not](skills/estilo-resposta/padrao-ia-not) | Redige texto humanizado, sem os padrões de escrita de IA catalogados pela Wikipédia (Signs of AI writing). |
| [ponytail](skills/estilo-resposta/ponytail) | Modo de dev sênior preguiçoso: a menor mudança que resolve a tarefa por completo, com resposta que se lê numa passada. |
| [ponytail-audit](skills/estilo-resposta/ponytail-audit) | Auditoria de qualidade do repo inteiro: bugs, falhas de segurança, o que quebra sob carga real, código arriscado sem teste, caminhos lentos e o que apagar, juntar ou d… |
| [ponytail-debt](skills/estilo-resposta/ponytail-debt) | Lista cada comentário `shortcut:` (e os `ponytail:` antigos) como registro de dívida técnica. |
| [ponytail-gain](skills/estilo-resposta/ponytail-gain) | Mostra a economia medida pelo ponytail (código, custo, velocidade) no benchmark. |
| [ponytail-help](skills/estilo-resposta/ponytail-help) | Referência rápida dos níveis, skills e comandos do ponytail. |
| [ponytail-review](skills/estilo-resposta/ponytail-review) | Revisão de qualidade de uma mudança: a lógica está certa, é segura, aguenta carga real, o código arriscado tem teste, é rápida e cada linha é necessária. |
| [unslop](skills/estilo-resposta/unslop) | Transforma uma UI com cara de gerada por IA numa interface desenhada, com personalidade própria. |

### Frontend e design (21)

Interface, design, acessibilidade, React/Next e mobile.

| Skill | O que faz |
|---|---|
| [alinhamento-optico-pill](skills/frontend/alinhamento-optico-pill) | Use ao criar ou revisar botões, chips, badges e tags em formato de pílula, com ícone e texto (border-radius 999px, rounded-full, botões só com ícone). |
| [apple-design](skills/frontend/apple-design) | A abordagem da Apple para design de interface e movimento fluido e físico, traduzida para a web. |
| [ask-sonner](skills/frontend/ask-sonner) | Guia do Sonner, a biblioteca de toasts para React: instalação, Toaster, toast(), toasts de promessa e carregamento, atualização e descarte. |
| [break-ui](skills/frontend/break-ui) | Tenta quebrar uma peça de UI com dados do pior caso: nomes longos, e-mails sem quebra, campos ausentes, listas vazias ou enormes. |
| [design-taste-frontend](skills/frontend/design-taste-frontend) | Taste skill 2.5.1: skill de frontend contra cara de IA genérica. |
| [emil-design-eng](skills/frontend/emil-design-eng) | A filosofia de engenharia de design de Emil Kowalski para acabamento de UI, componentes, decisões de animação e detalhes que fazem o software parecer bem feito. |
| [fixing-accessibility](skills/frontend/fixing-accessibility) | Audita e corrige problemas de acessibilidade em HTML: rótulos ARIA, navegação por teclado, foco, contraste e erros de formulário. |
| [frontend-design](skills/frontend/frontend-design) | Orientação para um design visual distinto e intencional ao criar uma interface nova ou reformular uma existente. |
| [i18next-localization](skills/frontend/i18next-localization) | Leva um app de textos fixos para localizado e traduzido continuamente com i18next (Locize opcional): configuração, t() e chaves. |
| [impeccable](skills/frontend/impeccable) | Use quando quiser desenhar, redesenhar, criticar, auditar, polir, simplificar, reforçar ou animar uma interface de frontend. |
| [mobile-native](skills/frontend/mobile-native) | Faz um app web parecer nativo no celular, com os pequenos ajustes de CSS e meta tags que o separam de um site no navegador. |
| [modern-web-guidance](skills/frontend/modern-web-guidance) | Ferramenta de busca de boas práticas modernas de desenvolvimento web. |
| [pick-ui-library](skills/frontend/pick-ui-library) | Escolhe a biblioteca certa para uma tarefa de frontend, a partir de uma lista curada: componentes básicos, toasts, gavetas, menus, gráficos, virtualização e estado. |
| [shadcn](skills/frontend/shadcn) | Gerencia componentes e projetos shadcn: adicionar, buscar, corrigir, depurar, estilizar e compor interfaces, incluindo chats. |
| [site-cinematografico](skills/frontend/site-cinematografico) | Cria sites cinematográficos de rolagem para apresentar produto, serviço, marca ou evento: vídeo gerado por IA vira sequência de quadros num canvas que anda com a rolagem. |
| [ui-ux-pro-max](skills/frontend/ui-ux-pro-max) | Inteligência de design UI/UX para web, mobile e desktop. |
| [vercel-composition-patterns](skills/frontend/vercel-composition-patterns) | Padrões de composição em React que escalam. |
| [vercel-react-best-practices](skills/frontend/vercel-react-best-practices) | Diretrizes de otimização de desempenho em React e Next.js, da engenharia da Vercel. |
| [web-design-guidelines](skills/frontend/web-design-guidelines) | Revisa código de interface quanto à conformidade com as diretrizes de interface da web. |
| [web-quality-audit](skills/frontend/web-quality-audit) | Faz uma auditoria de qualidade web com evidências: desempenho, acessibilidade, SEO, boas práticas e navegação por agentes. |
| [write-swift](skills/frontend/write-swift) | Como escrever Swift moderno: modelar com tipos de valor, segurança de concorrência do Swift 6 e concorrência acessível. |

### Animação de interface (6)

Vocabulário, auditoria e criação de animações de UI.

| Skill | O que faz |
|---|---|
| [animate](skills/animacao/animate) | Cria uma animação do zero, decidindo na ordem que define se ela fica boa: se deve animar, para quê, com qual ferramenta e com qual propriedade. |
| [animate-expo](skills/animacao/animate-expo) | Cria animações em React Native e Expo, decidindo na ordem que define se ficam boas: se deve animar, em qual thread roda e qual propriedade. |
| [animation-vocabulary](skills/animacao/animation-vocabulary) | Glossário de busca reversa: transforma uma descrição vaga de animação web no termo exato ("o pulo quando o popover abre" vira "Pop in"). |
| [find-animation-opportunities](skills/animacao/find-animation-opportunities) | Procura, no código ou na UI, lugares que deveriam animar e rejeita o que não deveria. |
| [improve-animations](skills/animacao/improve-animations) | Avalia o código de animação de um projeto como consultor sênior de movimento e gera uma auditoria priorizada com planos de implementação. |
| [review-animations](skills/animacao/review-animations) | Revisa código de animação e movimento com o padrão de qualidade da filosofia de Emil Kowalski. |

### Vídeo e áudio (27)

Remotion, Hyperframes, edição, legenda, efeitos sonoros, voz e avatar.

| Skill | O que faz |
|---|---|
| [brag](skills/video-audio/brag) | Transforma o site do projeto num vídeo de lançamento curto e bonito, feito com Hyperframes. |
| [earshot](skills/video-audio/earshot) | Cria sons quando um produto, jogo, página ou filme precisa de som e não há gravação: cliques, toggles, digitação e similares. |
| [editor-video](skills/video-audio/editor-video) | Edita vídeos falados (anúncio, Reels, TikTok, VSL, aula) no HyperFrames, com qualidade de agência: corta silêncios e erros, legenda, lettering e transições. |
| [heygen-avatar](skills/video-audio/heygen-avatar) | Cria um avatar HeyGen persistente, com rosto e voz reutilizáveis, renderizado com o HeyGen Avatar 6. |
| [heygen-video](skills/video-audio/heygen-video) | Gera vídeos de apresentador HeyGen pelo pipeline Video Agent v3: correção de proporção, engenharia de prompt, escolha de avatar e voz. |
| [hyperframes](skills/video-audio/hyperframes) | Leia antes de criar, editar, animar ou renderizar qualquer vídeo com HyperFrames (HTML renderizado em vídeo): filmes de lançamento, explicadores, gráficos, legendas e… |
| [hyperframes-cli](skills/video-audio/hyperframes-cli) | CLI do HyperFrames: cria projetos, checa quadros, edita linhas do tempo, visualiza, renderiza e compartilha; lê JSON e se recupera de falhas. |
| [hyperframes-registry](skills/video-audio/hyperframes-registry) | Cerca de 450 blocos e componentes prontos do HyperFrames, instalados como código editável: transições, sobreposições, títulos, legendas, gráficos e 3D. |
| [media-use](skills/video-audio/media-use) | Obtém ou cria mídia para um vídeo HyperFrames: música, efeitos sonoros, imagens, ícones, logos, narração, avatar, vídeo gerado, transcrições e cortes. |
| [prompt-motion-graphics](skills/video-audio/prompt-motion-graphics) | Monta, em português, o PROMPT pronto para gerar um vídeo de motion graphics feito com código (HTML + canvas + window.seek), com trilha e efeitos sonoros. |
| [real-sfx](skills/video-audio/real-sfx) | Design de som para vídeos de motion com sons gravados reais das bibliotecas do usuário e cues da uisfx, nunca sintetizados. |
| [real-sound](skills/video-audio/real-sound) | Cria trilhas realistas para vídeos e animações feitos com código, a partir de gravações reais licenciadas: lançamentos, tutoriais, logos e curtas. |
| [remotion-best-practices](skills/video-audio/remotion-best-practices) | Roteador de todas as skills do Remotion. |
| [remotion-captions](skills/video-audio/remotion-captions) | Transcreve, exibe e anima legendas no Remotion. |
| [remotion-create](skills/video-audio/remotion-create) | Cria um vídeo novo no Remotion. |
| [remotion-docs](skills/video-audio/remotion-docs) | Busca na documentação do Remotion. |
| [remotion-elements](skills/video-audio/remotion-elements) | Instala Elements (títulos, fundos, gráficos e estilos de legenda prontos) num projeto Remotion com `npx remotion elements use`. |
| [remotion-interactivity](skills/video-audio/remotion-interactivity) | Estrutura o markup do Remotion para que camadas, tempos e estilos sejam editáveis no Remotion Studio. |
| [remotion-license](skills/video-audio/remotion-license) | Responde dúvidas de licença do Remotion, cria projeto para checkout e gerencia membros e convites. |
| [remotion-maps](skills/video-audio/remotion-maps) | Conhecimento sobre animação de mapas no Remotion. |
| [remotion-markup](skills/video-audio/remotion-markup) | Boas práticas de conteúdo, animação e efeitos no Remotion. |
| [remotion-multimedia](skills/video-audio/remotion-multimedia) | Uso do Mediabunny com o Remotion. |
| [remotion-render](skills/video-audio/remotion-render) | Exporta um vídeo, uma imagem fixa ou uma linha do tempo OpenTimelineIO editável do Remotion. |
| [remotion-saas](skills/video-audio/remotion-saas) | Cria um app com Remotion. |
| [remotion-studio](skills/video-audio/remotion-studio) | Pré-visualiza um vídeo do Remotion. |
| [remotion-upgrade](skills/video-audio/remotion-upgrade) | Atualiza o Remotion e pacotes relacionados. |
| [video](skills/video-audio/video) | Use ao criar vídeo com ferramentas de IA ou código, ou para escolher a abordagem (gravação de tela, avatar de IA, vídeo gerado ou template). |

### Conteúdo (1)

Escrita de copy para páginas e anúncios.

| Skill | O que faz |
|---|---|
| [copywriting](skills/conteudo/copywriting) | Use ao escrever ou reescrever o texto de uma página (início, landing, preços, funcionalidade) ou escolher o título e a promessa que abrem a mensagem. |

### Qualidade e segurança (7)

Auditorias, testes E2E e revisão de segurança.

| Skill | O que faz |
|---|---|
| [audit-project](skills/qualidade-seguranca/audit-project) | Use para pedir uma auditoria técnica, checagem de saúde ou revisão completa de um projeto ou do ambiente de desenvolvimento. |
| [audit-website](skills/qualidade-seguranca/audit-website) | Audita um site com a CLI squirrelscan ou o servidor MCP hospedado, e corrige os achados no código. |
| [playwright-best-practices](skills/qualidade-seguranca/playwright-best-practices) | Use ao escrever testes Playwright, corrigir testes instáveis, depurar falhas, montar Page Object Model, configurar CI/CD ou mockar APIs. |
| [prune-tests](skills/qualidade-seguranca/prune-tests) | Remove testes que não protegem nenhum comportamento. |
| [security-audit](skills/qualidade-seguranca/security-audit) | Orientação de segurança e revisão de vulnerabilidades para código, APIs, serviços, CLIs, bibliotecas e daemons. |
| [semgrep](skills/qualidade-seguranca/semgrep) | Roda uma varredura de segurança com Semgrep: detecta linguagens, escolhe conjuntos de regras, mostra o plano para aprovação e executa. |
| [webapp-testing](skills/qualidade-seguranca/webapp-testing) | Ferramenta para interagir e testar aplicações web locais com Playwright. |

### Automação (3)

Navegador, desktop e grafo de conhecimento.

| Skill | O que faz |
|---|---|
| [agent-browser](skills/automacao/agent-browser) | CLI de automação de navegador para agentes de IA. |
| [agent-desktop](skills/automacao/agent-desktop) | Opera apps de desktop no macOS, Windows e Linux pelas árvores de acessibilidade nativas. |
| [graphify](skills/automacao/graphify) | Use para perguntas sobre a arquitetura, as relações entre arquivos ou o conteúdo de um projeto, sobretudo quando existir graphify-out/. |

### Banco e backend (1)

Postgres e Supabase.

| Skill | O que faz |
|---|---|
| [supabase-postgres-best-practices](skills/banco-backend/supabase-postgres-best-practices) | Boas práticas de Postgres mantidas pela Supabase, para Postgres em qualquer lugar. |
<!-- catalogo:fim -->

## Para quem mantém

- Uma pasta por skill, com o mesmo nome do campo `name:` do `SKILL.md`.
- Skill nova entra em `skills/<categoria>/<nome>/`. Categoria nova exige uma linha em `CATEGORIAS` no `scripts/catalogo.mjs`.
- Depois de mudar qualquer skill: `node scripts/catalogo.mjs` (regera o catálogo) e `node scripts/catalogo.mjs --check` (valida).
