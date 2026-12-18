// Demo logic — fetch the snapshot's canonical TSV once, cache in memory, answer locally. Never call an API.
let rows = null;
async function load() {
  if (!rows) {
    const text = await (await fetch('../data/awesome-remote-job/canonical.tsv')).text();
    rows = text.split('\n').filter(Boolean).map(l => l.split('\t'));
  }
  return rows;
}
document.getElementById('go').addEventListener('click', async () => {
  const table = document.getElementById('table').value;
  const q = document.getElementById('q').value.trim().toLowerCase();
  const all = await load();
  const mine = all.filter(r => r[0] === table);
  const exact = mine.find(r => r[3].toLowerCase() === q);
  const partial = exact ? [exact] : mine.filter(r => r[3].toLowerCase().includes(q) || r[5].toLowerCase().includes(q));
  const out = document.getElementById('out');
  out.textContent = JSON.stringify(partial.map(r => ({
    name: r[3], section: r[1], url: r[4], description: r[5]
  })), null, 2);
});
