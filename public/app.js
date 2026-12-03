// Si el HTML se abre desde el propio despliegue usa ese dominio; abierto como archivo local apunta a la API en Vercel (CORS).
const API_URL = location.protocol === 'file:' ? 'https://fastapi-peliculas.vercel.app' : location.origin;

const $ = (id) => document.getElementById(id);
let token = localStorage.getItem('token');

function showMessage(text, isError = false) {
  const box = $('message');
  box.textContent = text;
  box.className = isError ? 'error' : '';
  clearTimeout(showMessage.timer);
  showMessage.timer = setTimeout(() => box.classList.add('hidden'), 3000);
}

async function api(path, options = {}) {
  const res = await fetch(API_URL + path, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...(token && { Authorization: `Bearer ${token}` }) },
  });
  const data = await res.json().catch(() => null);
  if (res.status === 401 || res.status === 403) logout();
  if (!res.ok) {
    const detail = data?.detail ?? data?.message;
    throw new Error(Array.isArray(detail) ? detail.map((d) => `${d.loc.at(-1)}: ${d.msg}`).join(', ') : detail || `Error ${res.status}`);
  }
  return data;
}

function render() {
  $('login-section').classList.toggle('hidden', !!token);
  $('app-section').classList.toggle('hidden', !token);
  if (token) {
    $('session-info').textContent = 'Sesión iniciada con JWT ✔';
    loadMovies();
  }
}

function logout() {
  token = null;
  localStorage.removeItem('token');
  render();
}

async function loadMovies() {
  try {
    const movies = await api('/movies');
    const tbody = $('movies');
    tbody.innerHTML = '';
    for (const m of movies) {
      const tr = document.createElement('tr');
      for (const v of [m.id, m.title, m.overview, m.year, m.rating, m.category]) {
        const td = document.createElement('td');
        td.textContent = v; // textContent evita inyectar HTML
        tr.appendChild(td);
      }
      const actions = document.createElement('td');
      actions.className = 'actions';
      actions.innerHTML = '<button class="small secondary">Editar</button><button class="small danger">Eliminar</button>';
      actions.children[0].onclick = () => startEdit(m);
      actions.children[1].onclick = () => deleteMovie(m.id);
      tr.appendChild(actions);
      tbody.appendChild(tr);
    }
    if (!movies.length) tbody.innerHTML = '<tr><td colspan="7">No hay películas registradas.</td></tr>';
  } catch (e) {
    showMessage(e.message, true);
  }
}

function startEdit(m) {
  $('movie-id').value = m.id;
  for (const f of ['title', 'overview', 'year', 'rating', 'category']) $(f).value = m[f];
  $('form-title').textContent = `Editar película #${m.id}`;
  $('cancel-edit').classList.remove('hidden');
  $('movie-form').scrollIntoView({ behavior: 'smooth' });
}

function resetForm() {
  $('movie-form').reset();
  $('movie-id').value = '';
  $('form-title').textContent = 'Nueva película';
  $('cancel-edit').classList.add('hidden');
}

async function deleteMovie(id) {
  if (!confirm(`¿Eliminar la película #${id}?`)) return;
  try {
    const r = await api(`/movies/${id}`, { method: 'DELETE' });
    showMessage(r.message);
    loadMovies();
  } catch (e) {
    showMessage(e.message, true);
  }
}

$('login-form').onsubmit = async (e) => {
  e.preventDefault();
  try {
    token = await api('/login', {
      method: 'POST',
      body: JSON.stringify({ email: $('email').value, password: $('password').value }),
    });
    localStorage.setItem('token', token);
    showMessage('Inicio de sesión correcto');
    render();
  } catch (err) {
    showMessage(err.message, true);
  }
};

$('movie-form').onsubmit = async (e) => {
  e.preventDefault();
  const id = $('movie-id').value;
  const movie = {
    title: $('title').value,
    overview: $('overview').value,
    year: Number($('year').value),
    rating: Number($('rating').value),
    category: $('category').value,
  };
  try {
    const r = await api(id ? `/movies/${id}` : '/movies', { method: id ? 'PUT' : 'POST', body: JSON.stringify(movie) });
    showMessage(r.message);
    resetForm();
    loadMovies();
  } catch (err) {
    showMessage(err.message, true);
  }
};

$('cancel-edit').onclick = resetForm;
$('reload').onclick = loadMovies;
$('logout').onclick = logout;
render();
