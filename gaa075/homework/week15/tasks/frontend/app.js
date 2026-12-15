const select = s => document.querySelector(s);
async function refresh(path = '', method = 'GET', body) {
  select('[role=alert]').textContent = '';
  try {
    const response = await fetch('/api/tasks' + path, {
      method, headers: {'Content-Type':'application/json'}, body: JSON.stringify(body)
    });
    if (!response.ok) throw Error(response.status);
    if (method !== 'GET') {
      if (method === 'POST') select('form').reset();
      return refresh();
    }
    const rows = await response.json();
    const finished = rows.filter(row => row.done).length;
    select('#count').textContent = finished + ' of ' + rows.length + ' complete';
    select('progress').value = finished / (rows.length || 1);
    select('ul').textContent = rows.length ? '' : 'Add your first assignment above.';
    for (const row of rows) {
      const li = document.createElement('li');
      const check = document.createElement('input');
      check.type = 'checkbox';
      check.checked = Boolean(row.done);
      check.setAttribute('aria-label', 'Complete ' + row.title);
      check.onchange = () => refresh('/' + row.id, 'PATCH', {done:check.checked});
      const title = document.createElement('span');
      title.textContent = row.title;
      const remove = document.createElement('button');
      remove.className = 'remove';
      remove.textContent = 'Delete';
      remove.onclick = () => refresh('/' + row.id, 'DELETE');
      li.append(check, title, remove);
      select('ul').append(li);
    }
  } catch {
    select('[role=alert]').textContent = 'Unable to sync tasks. Reload to try again.';
  }
}
select('form').onsubmit = event => {
  event.preventDefault();
  refresh('', 'POST', {title:select('form input').value});
};
refresh();
