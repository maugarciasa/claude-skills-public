# Classificação de achados

Todo achado carrega **severidade**, **confiança** e (quando houver recomendação)
**impacto × esforço**.

## Severidade

| Nível | Critério — o que precisa ser verdade |
|---|---|
| **CRÍTICO** | Já permite, hoje, invasão, vazamento, perda/corrupção de dados, acesso não autorizado ou indisponibilidade severa. Exige caminho de exploração ou falha descrito de forma concreta. |
| **ALTO** | Defeito real com impacto sério, mas condicionado (precisa de outro passo, ou dispara só em cenário previsível). Corrigir em curto prazo. |
| **MÉDIO** | Gera bug, retrabalho, performance pior ou risco futuro. Não há dano imediato. |
| **BAIXO** | Melhoria recomendada, impacto limitado, sem urgência. |
| **INFORMATIVO** | Observação, organização, boa prática, oportunidade. Não é defeito. |

Regra anti-inflação: se você não consegue escrever **uma frase de impacto concreto**
("um usuário da loja A consegue ler venda da loja B"), não é CRÍTICO nem ALTO.
Ausência de boa prática, sozinha, é MÉDIO ou menos.

## Confiança

| Nível | Quando usar |
|---|---|
| **Alta** | Li o código/config e o comportamento é determinístico a partir do que li; ou reproduzi com um comando. |
| **Média** | A evidência é forte mas indireta (padrão consistente em vários arquivos, saída de ferramenta sem eu ter lido a implementação). |
| **Baixa** | Hipótese plausível a partir de sinais. **Escreva "Necessita validação:" antes do título e diga exatamente qual verificação resolveria.** |

Nunca apresente hipótese como fato. É melhor um relatório com cinco "necessita
validação" honestos do que um com cinco certezas erradas.

## Impacto × Esforço

Impacto: **Alto** (risco de segurança/dados, ou dor diária de todo mundo) ·
**Médio** (dor recorrente ou risco contido) · **Baixo** (polimento).
Esforço: **Baixo** (< 1h, mudança local) · **Médio** (algumas horas, um módulo) ·
**Alto** (dias, migração, mudança de contrato).

Prioridade = alto impacto + baixo esforço primeiro. Isso alimenta os Quick Wins
e o TOP 10.

## Bug ≠ dívida ≠ preferência

Rotule explicitamente. São coisas diferentes e viram ações diferentes:

| Rótulo | Definição |
|---|---|
| **Bug** | O código não faz o que ele mesmo promete. |
| **Vulnerabilidade** | Um agente não autorizado consegue algo que não deveria. |
| **Risco** | Ainda não quebrou, mas a probabilidade é real e o custo alto. |
| **Dívida técnica** | Funciona, mas o custo de mudar cresce com o tempo. |
| **Melhoria opcional** | Ganho real, ninguém está sangrando. |
| **Preferência arquitetural** | Você faria diferente. **Não vai para o relatório como problema** — no máximo uma linha na seção de melhorias estruturais, marcada como preferência. |

## Filtro de falso positivo

Descarte o achado se qualquer resposta for "não":

1. Eu li o trecho que estou criticando (não só o nome do arquivo)?
2. Consigo citar arquivo:linha, comando+saída, ou a configuração exata?
3. O impacto é descritível em uma frase concreta?
4. Isso contraria o que o projeto declara em CLAUDE.md/AGENTS.md/docs — ou é só
   diferente do que eu faria?

Casos que costumam virar falso positivo:
- "Falta Redis/CQRS/observabilidade" num projeto pequeno que não precisa.
- "Sem cobertura de testes" quando existe teste, só que em outro diretório.
- "Segredo hardcoded" quando é placeholder de `.env.example` ou chave publicável.
- "Sem índice" numa tabela de 30 linhas.
- "Sem tratamento de erro" quando o framework trata na borda.
- Regra tida como violada, mas o projeto documenta a exceção de propósito.

## Overengineering

Só recomende tecnologia nova com benefício concreto e proporcional. Kubernetes,
microservices, Kafka, Redis, event sourcing, CQRS, repository pattern e stack de
observabilidade **não entram por padrão**. Pergunte: quantos usuários, quantos
devs, qual o custo mensal, quem mantém? Se a resposta não justifica, a recomendação
certa costuma ser a simples (um índice, uma constraint, um teste, uma variável).
