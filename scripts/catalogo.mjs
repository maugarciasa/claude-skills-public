#!/usr/bin/env node
// Valida cada skill em skills/<categoria>/<skill>/ e gera o catálogo do README.md.
//   node scripts/catalogo.mjs          reescreve o catálogo entre os marcadores
//   node scripts/catalogo.mjs --check  só valida; sai com 1 se algo estiver errado ou desatualizado
import { readdirSync, readFileSync, writeFileSync, existsSync, statSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const RAIZ = join(dirname(fileURLToPath(import.meta.url)), '..');
const SKILLS = join(RAIZ, 'skills');
const README = join(RAIZ, 'README.md');
const INICIO = '<!-- catalogo:inicio -->';
const FIM = '<!-- catalogo:fim -->';
const checar = process.argv.includes('--check');
// Descrições em português, mostradas no catálogo; o SKILL.md segue em inglês onde estava.
const DESCRICOES_PT = JSON.parse(readFileSync(join(RAIZ, 'scripts', 'descricoes-pt.json'), 'utf8'));
const encontradas = new Set();

const CATEGORIAS = {
  metodo: ['Método de trabalho', 'Planejar, depurar, testar, revisar e entregar. Inclui o ciclo obra/superpowers e utilitários de engenharia.'],
  'estilo-resposta': ['Estilo de resposta', 'Modos que mudam como o agente escreve: caveman, ponytail e anti-"cara de IA".'],
  frontend: ['Frontend e design', 'Interface, design, acessibilidade, React/Next e mobile.'],
  animacao: ['Animação de interface', 'Vocabulário, auditoria e criação de animações de UI.'],
  'video-audio': ['Vídeo e áudio', 'Remotion, Hyperframes, edição, legenda, efeitos sonoros, voz e avatar.'],
  conteudo: ['Conteúdo', 'Escrita de copy para páginas e anúncios.'],
  'qualidade-seguranca': ['Qualidade e segurança', 'Auditorias, testes E2E e revisão de segurança.'],
  automacao: ['Automação', 'Navegador, desktop e grafo de conhecimento.'],
  'banco-backend': ['Banco e backend', 'Postgres e Supabase.'],
};

// Frontmatter mínimo (chave: valor, com continuação indentada e blocos > | ).
function frontmatter(texto) {
  const m = texto.replace(/^﻿/, '').replace(/\r\n/g, '\n').match(/^---\n([\s\S]*?)\n---/);
  if (!m) return null;
  const out = {};
  const linhas = m[1].split('\n');
  for (let i = 0; i < linhas.length; i++) {
    const k = linhas[i].match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
    if (!k) continue;
    let [, chave, valor] = k;
    if (/^[>|][+-]?$/.test(valor.trim()) || valor === '') {
      const partes = [];
      while (i + 1 < linhas.length && /^\s+\S|^\s*$/.test(linhas[i + 1]) && !/^[A-Za-z0-9_-]+:/.test(linhas[i + 1])) partes.push(linhas[++i].trim());
      valor = partes.join(' ');
    }
    out[chave] = valor.trim().replace(/^(['"])([\s\S]*)\1$/, '$2');
  }
  return out;
}

function resumo(d) {
  const limpo = d.replace(/\s+/g, ' ').replace(/\|/g, '\\|').trim();
  const frase = limpo.match(/^.*?[.!?](?=\s|$)/)?.[0] ?? limpo;
  return (frase.length > 170 ? frase.slice(0, 167).trimEnd() + '…' : frase) || '(sem descrição)';
}

const erros = [];
const porCategoria = {};
for (const cat of readdirSync(SKILLS).sort()) {
  const dirCat = join(SKILLS, cat);
  if (!statSync(dirCat).isDirectory()) continue;
  if (!CATEGORIAS[cat]) erros.push(`categoria sem descrição no script: ${cat}`);
  for (const nome of readdirSync(dirCat).sort()) {
    const dir = join(dirCat, nome);
    if (!statSync(dir).isDirectory()) { erros.push(`arquivo solto em skills/${cat}: ${nome}`); continue; }
    const arq = join(dir, 'SKILL.md');
    if (!existsSync(arq)) { erros.push(`skills/${cat}/${nome}: sem SKILL.md`); continue; }
    const fm = frontmatter(readFileSync(arq, 'utf8'));
    if (!fm) { erros.push(`skills/${cat}/${nome}: SKILL.md sem frontmatter`); continue; }
    if (!fm.name) erros.push(`skills/${cat}/${nome}: frontmatter sem name`);
    else if (fm.name !== nome) erros.push(`skills/${cat}/${nome}: name "${fm.name}" difere da pasta`);
    if (!fm.description) erros.push(`skills/${cat}/${nome}: frontmatter sem description`);
    encontradas.add(nome);
    if (!DESCRICOES_PT[nome]) erros.push(`skills/${cat}/${nome}: sem descrição em português em scripts/descricoes-pt.json`);
    (porCategoria[cat] ??= []).push({ nome, desc: DESCRICOES_PT[nome] ?? fm.description ?? '' });
  }
}

for (const nome of Object.keys(DESCRICOES_PT)) if (!encontradas.has(nome)) erros.push(`descrição sobrando, sem skill: ${nome}`);

const total = Object.values(porCategoria).reduce((n, l) => n + l.length, 0);
let md = `${total} skills em ${Object.keys(porCategoria).length} categorias.\n`;
for (const cat of Object.keys(CATEGORIAS)) {
  const lista = porCategoria[cat];
  if (!lista) continue;
  md += `\n### ${CATEGORIAS[cat][0]} (${lista.length})\n\n${CATEGORIAS[cat][1]}\n\n| Skill | O que faz |\n|---|---|\n`;
  for (const { nome, desc } of lista) md += `| [${nome}](skills/${cat}/${nome}) | ${resumo(desc)} |\n`;
}

const atual = readFileSync(README, 'utf8').replace(/\r\n/g, '\n');
const a = atual.indexOf(INICIO), b = atual.indexOf(FIM);
if (a < 0 || b < a) erros.push('README.md sem os marcadores do catálogo');
else {
  const novo = atual.slice(0, a + INICIO.length) + '\n' + md + atual.slice(b);
  if (checar) { if (novo !== atual) erros.push('catálogo do README desatualizado: rode node scripts/catalogo.mjs'); }
  else writeFileSync(README, novo);
}

if (erros.length) { console.error(erros.map((e) => 'ERRO ' + e).join('\n')); process.exit(1); }
console.log(`ok: ${total} skills validadas${checar ? '' : ', catálogo gerado'}`);
