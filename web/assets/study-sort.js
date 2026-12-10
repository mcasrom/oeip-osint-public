(() => {
  const list = document.getElementById('study-list');
  const select = document.getElementById('study-sort');
  if (!list || !select) return;
  const rows = Array.from(list.querySelectorAll('.doc-row'));
  const value = (row, key) => row.dataset[key] || '';
  const sort = (key) => {
    const sorted = [...rows].sort((a, b) => {
      if (key === 'publicado' || key === 'datos') return value(b, key).localeCompare(value(a, key));
      if (key === 'tipo') return value(a, key).localeCompare(value(b, key)) || Number(value(a, 'interest')) - Number(value(b, 'interest'));
      return Number(value(a, 'interest')) - Number(value(b, 'interest'));
    });
    sorted.forEach((row) => list.appendChild(row));
  };
  select.addEventListener('change', () => sort(select.value));
  sort(select.value);
})();
