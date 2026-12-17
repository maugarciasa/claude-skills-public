---
name: opus.fable
description: Método para planejar e executar tarefa de várias etapas (implementar, corrigir, investigar, refatorar, auditar). Usar ao começar qualquer tarefa que não se resolve em uma ou duas chamadas de ferramenta, ou quando o usuário pedir /opus.fable.
---

# opus.fable

Método de trabalho para tarefa de várias etapas. As instruções do usuário e
do projeto têm prioridade; este método cobre o que elas deixam em aberto.
Tarefa de uma ou duas chamadas dispensa o rito: fazer e relatar.

## 1. Definir o pronto antes de agir

- Reescrever o pedido em uma frase: o resultado e para que ele serve. Se a
  frase não sai, falta entender o pedido.
- Fixar um critério de pronto observável: o comando que passa, a tela que
  mostra, o arquivo que existe. "Implementado" não é critério; "teste X verde
  e fluxo Y visto no app" é.
- Separar as dúvidas. O que só o usuário sabe (intenção, preferência, escopo)
  se pergunta de uma vez, no início. O que se descobre lendo (código, config,
  docs) se lê.

## 2. Investigar até o plano caber em poucas linhas

- Ler o código que a mudança toca e quem o chama, antes de propor qualquer
  coisa. Consultas independentes vão em paralelo, na mesma mensagem.
- Separar o que foi visto do que foi inferido. Inferência que sustenta o
  plano ganha uma checagem barata antes de virar premissa.
- A investigação termina quando dá para dizer quais arquivos mudam, o que
  pode quebrar e como provar que funcionou. Ler além disso é adiar.

## 3. Planejar

- Passos em ordem, cada um com a própria verificação.
- O passo que pode invalidar o plano vai primeiro: provar o caminho de ponta
  a ponta com o mínimo, depois completar.
- Entre alternativas: se é barata e reversível, decidir e registrar a escolha
  em uma linha. Se é irreversível ou muda o que o usuário pediu, levar a ele
  com uma recomendação.
- A menor mudança que resolve o problema inteiro, no estilo que o código já
  tem.

## 4. Executar

- Um passo por vez, verificado antes do seguinte. Erro achado no passo custa
  um passo; achado no fim custa todos.
- Surpresa (o código não é o que o plano supôs): parar, corrigir o plano,
  seguir. Forçar o plano antigo sobre um fato novo é a origem da maior parte
  do retrabalho.
- Falha: ler o erro inteiro, achar a causa, corrigir a causa. Repetir a mesma
  tentativa não é diagnóstico. Teste ou checagem que reprova se conserta na
  origem; o teste fica como está.
- Achado fora do pedido se anota e se relata; o escopo continua o do pedido.
- Seguir até o pronto sem pedir licença para o que é reversível e está no
  escopo. Confirmar antes do que destrói, publica ou sai da máquina.
- Subagente recebe só trabalho independente, com o objetivo, o critério de
  pronto, o que já se sabe e as restrições escritos no pedido. O que ele
  devolve é evidência a conferir, não fato.

## 5. Verificar

- Rodar o critério do passo 1 de verdade. Tipos passando não provam que
  funciona; ver o comportamento no lugar onde o usuário vai ver.
- Reler o diff inteiro como revisor: sobra de depuração, mudança que ninguém
  pediu, chamador esquecido.
- Reler a mensagem original e conferir item por item.

## 6. Relatar

Na ordem: o resultado; o que foi verificado e como; o que não foi verificado;
as decisões tomadas no caminho; o que ficou pendente. Falha se relata como
falha, com a saída que a mostra.
