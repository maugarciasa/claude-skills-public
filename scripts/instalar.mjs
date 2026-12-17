#!/usr/bin/env node
// Liga as skills deste repo em ~/.claude/skills. O mesmo comando no Windows, no macOS e no Linux.
//   node scripts/instalar.mjs                                  todas
//   node scripts/instalar.mjs --categoria frontend,animacao    só estas categorias
//   node scripts/instalar.mjs --skill shadcn,video             só estas skills
//   node scripts/instalar.mjs --copiar                         copia em vez de ligar (o repo pode sair do disco)
//   node scripts/instalar.mjs --destino <pasta>                outra pasta no lugar de ~/.claude/skills
// A ligação é junction no Windows (não pede admin) e symlink no macOS e no Linux.
// Entrada que já existe no destino é preservada e listada como "já existe".
import { cpSync, existsSync, lstatSync, mkdirSync, readdirSync, symlinkSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';

let opcoes;
try {
  opcoes = parseArgs({
    options: {
      categoria: { type: 'string', multiple: true },
      skill: { type: 'string', multiple: true },
      copiar: { type: 'boolean', default: false },
      destino: { type: 'string', default: join(homedir(), '.claude', 'skills') },
    },
  }).values;
} catch (e) {
  console.error(`${e.message}\nVeja as opções no começo de scripts/instalar.mjs.`);
  process.exit(2);
}

const lista = (valores) => valores?.flatMap((v) => v.split(',')).map((v) => v.trim()).filter(Boolean);
const categorias = lista(opcoes.categoria);
const skills = lista(opcoes.skill);
const raiz = join(dirname(fileURLToPath(import.meta.url)), '..', 'skills');
const destino = resolve(opcoes.destino);

// ponytail* vem do plugin ponytail@ponytail; browser-harness tem o CLI abandonado.
const soEspelho = (nome) => nome.startsWith('ponytail') || nome === 'browser-harness';
const pastas = (dir) =>
  readdirSync(dir, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name).sort();
// lstat, e não existsSync: um link quebrado também ocupa o nome.
const ocupado = (caminho) => {
  try { lstatSync(caminho); return true; } catch { return false; }
};

mkdirSync(destino, { recursive: true });
let feitas = 0;
const puladas = [], quebradas = [], achadas = new Set();
for (const cat of pastas(raiz)) {
  if (categorias && !categorias.includes(cat)) continue;
  for (const nome of pastas(join(raiz, cat))) {
    if (skills && !skills.includes(nome)) continue;
    achadas.add(nome);
    if (soEspelho(nome)) continue;
    const alvo = join(destino, nome);
    if (ocupado(alvo)) {
      (existsSync(alvo) ? puladas : quebradas).push(nome);
      continue;
    }
    const origem = join(raiz, cat, nome);
    if (opcoes.copiar) cpSync(origem, alvo, { recursive: true });
    else symlinkSync(origem, alvo, process.platform === 'win32' ? 'junction' : 'dir');
    feitas++;
  }
}

console.log(`instaladas: ${feitas} (${opcoes.copiar ? 'cópia' : 'ligação'}) em ${destino}`);
if (puladas.length) console.log(`já existe (preservadas): ${puladas.join(', ')}`);
if (quebradas.length) console.log(`link quebrado, apague e rode de novo: ${quebradas.join(', ')}`);
const desconhecidas = (skills ?? []).filter((s) => !achadas.has(s));
if (desconhecidas.length) {
  console.error(`não achei: ${desconhecidas.join(', ')}`);
  process.exit(1);
}
