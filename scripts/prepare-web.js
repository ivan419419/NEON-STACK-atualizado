'use strict';

const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..');
const webDir = path.join(root, 'www');

const files = [
  'index.html',
  'NEON-STACK-atualizado.html',
  'privacy.html',
  'telegram-web-app.js'
];

function copyFile(relative) {
  const from = path.join(root, relative);
  if (!fs.existsSync(from)) return;
  const to = path.join(webDir, relative);
  fs.mkdirSync(path.dirname(to), { recursive: true });
  fs.copyFileSync(from, to);
  console.log('copiado:', relative);
}

fs.rmSync(webDir, { recursive: true, force: true });
fs.mkdirSync(webDir, { recursive: true });

for (const file of files) copyFile(file);

console.log('www pronta em', webDir);
