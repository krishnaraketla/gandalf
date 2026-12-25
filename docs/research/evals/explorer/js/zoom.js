// zoom.js: full-screen figure, toast and copy
const $ = s => document.querySelector(s);
const dialog = $('.zoom');
function openZoom(f) {
  dialog.classList.remove('in');
  const img = dialog.querySelector('img'); img.src = figure(f.key); img.alt = f.caption;
  dialog.querySelector('p').textContent = `${f.caption} (${f.credit})`;
  dialog.showModal();
}
dialog.addEventListener('click', e => e.target.tagName === 'IMG' ? dialog.classList.toggle('in') : dialog.close());

let toastTimer;
function toast(msg) {
  const t = $('.toast'); t.textContent = msg; t.classList.add('on');
  clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove('on'), 1500);
}
async function copy(url) {
  try { await navigator.clipboard.writeText(url); toast('Link copied'); } catch { prompt('Copy this link', url); }
}
