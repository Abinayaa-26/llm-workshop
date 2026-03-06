const oldDoc = document.getElementById('oldDoc');
const newDoc = document.getElementById('newDoc');
const uploadOld = document.getElementById('uploadOld');
const uploadNew = document.getElementById('uploadNew');
const analyzeBtn = document.getElementById('analyzeBtn');
const resultsEl = document.getElementById('results');
const summaryEl = document.getElementById('summary');
const itemsEl = document.getElementById('items');
const errorEl = document.getElementById('error');
const loadingEl = document.getElementById('loading');

function hide(el) { el.classList.add('hidden'); }
function show(el) { el.classList.remove('hidden'); }

uploadOld.onchange = async (e) => {
  const f = e.target.files?.[0];
  if (f && (f.name.endsWith('.txt') || f.name.endsWith('.md'))) {
    oldDoc.value = await new Promise((r,j) => { const R = new FileReader(); R.onload = () => r(R.result); R.onerror = j; R.readAsText(f); });
  }
  e.target.value = '';
};
uploadNew.onchange = async (e) => {
  const f = e.target.files?.[0];
  if (f && (f.name.endsWith('.txt') || f.name.endsWith('.md'))) {
    newDoc.value = await new Promise((r,j) => { const R = new FileReader(); R.onload = () => r(R.result); R.onerror = j; R.readAsText(f); });
  }
  e.target.value = '';
};

analyzeBtn.onclick = async () => {
  const oldText = oldDoc.value.trim();
  const newText = newDoc.value.trim();
  if (!oldText) { errorEl.textContent = 'Enter the old document.'; show(errorEl); return; }
  if (!newText) { errorEl.textContent = 'Enter the new document.'; show(errorEl); return; }
  hide(resultsEl); hide(errorEl); show(loadingEl); analyzeBtn.disabled = true;
  try {
    const res = await fetch('/api/detect', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ old_document: oldText, new_document: newText }) });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Analysis failed');
    summaryEl.textContent = data.summary || 'No summary.';
    itemsEl.innerHTML = (data.items && data.items.length) ? data.items.map(i => {
      const esc = s => { const d = document.createElement('div'); d.textContent = s; return d.innerHTML; };
      return `<div class="item ${i.type.toLowerCase()}"><h4>${i.emoji || '▪️'} ${i.type}</h4>${i.old_text ? `<blockquote><strong>Old:</strong> ${esc(i.old_text)}</blockquote>` : ''}${i.new_text ? `<blockquote><strong>New:</strong> ${esc(i.new_text)}</blockquote>` : ''}${i.impact ? `<p><strong>Impact:</strong> ${esc(i.impact)}</p>` : ''}${i.action_needed ? `<p><strong>Action:</strong> ${esc(i.action_needed)}</p>` : ''}</div>`;
    }).join('') : '<p style="color:var(--text-muted)">No drift detected.</p>';
    show(resultsEl);
  } catch (e) {
    errorEl.textContent = e.message;
    show(errorEl);
  } finally {
    hide(loadingEl);
    analyzeBtn.disabled = false;
  }
};
