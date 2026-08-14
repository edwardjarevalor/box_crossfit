const form = document.getElementById('loginForm');
const message = document.getElementById('message');
const authPanel = document.getElementById('authPanel');
const welcomePanel = document.getElementById('welcomePanel');
const systemStatusValue = document.getElementById('systemStatusValue');
const athleteValue = document.getElementById('athleteValue');
const classesValue = document.getElementById('classesValue');
const membershipsValue = document.getElementById('membershipsValue');
const paymentsValue = document.getElementById('paymentsValue');
const modulesGrid = document.getElementById('modulesGrid');

const showWelcomeState = (username) => {
  if (authPanel) authPanel.classList.add('hidden');
  if (welcomePanel) welcomePanel.classList.remove('hidden');
  if (message) {
    message.className = 'message success';
    message.textContent = `Bienvenido ${username}`;
  }
};

const updateSystemStatus = async () => {
  if (!systemStatusValue) return;
  systemStatusValue.textContent = 'Verificando...';

  try {
    const response = await fetch('http://127.0.0.1:5005/health');
    if (response.ok) {
      systemStatusValue.textContent = 'Operativo';
    } else {
      systemStatusValue.textContent = 'Sin respuesta';
    }
  } catch (error) {
    systemStatusValue.textContent = 'Sin conexión';
  }
};

const renderModules = (modules = []) => {
  if (!modulesGrid) return;

  modulesGrid.innerHTML = '';

  modules.forEach((module) => {
    const card = document.createElement('div');
    card.className = 'module-card';
    card.innerHTML = `
      <h4>${module.name}</h4>
      <p>${module.description}</p>
      <span class="endpoint">${module.endpoint}</span>
    `;
    modulesGrid.appendChild(card);
  });
};

const loadDashboardData = async () => {
  try {
    const response = await fetch('http://127.0.0.1:5005/frontend/dashboard-data');
    const data = await response.json();

    if (!response.ok) {
      throw new Error('No se pudieron cargar los datos del dashboard');
    }

    if (athleteValue) athleteValue.textContent = data.stats?.athletes ?? '0';
    if (classesValue) classesValue.textContent = data.stats?.classes ?? '0';
    if (membershipsValue) membershipsValue.textContent = data.stats?.memberships ?? '0';
    if (paymentsValue) paymentsValue.textContent = data.stats?.payments ?? '0';
    renderModules(data.modules || []);
  } catch (error) {
    console.error(error);
  }
};

const bindTabs = () => {
  const activateTab = (targetId) => {
    document.querySelectorAll('.tab-btn').forEach((item) => item.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach((content) => content.classList.remove('active'));

    const selectedButton = document.querySelector(`.tab-btn[data-target="${targetId}"]`);
    if (selectedButton) selectedButton.classList.add('active');

    const target = document.getElementById(targetId);
    if (target) target.classList.add('active');
  };

  document.querySelectorAll('.tab-btn').forEach((button) => {
    button.addEventListener('click', () => activateTab(button.dataset.target));
  });

  document.querySelectorAll('.nav-item').forEach((item) => {
    item.addEventListener('click', (event) => {
      event.preventDefault();
      if (item.dataset.target) activateTab(item.dataset.target);
    });
  });
};

if (form && message) {
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    message.className = 'message';
    message.textContent = '';

    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;

    try {
      const response = await fetch('http://127.0.0.1:5005/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'No se pudo iniciar sesión');
      }

      localStorage.setItem('token', data.token);
      showWelcomeState(data.user?.username || username);
      await updateSystemStatus();
      console.log('Login OK', data);
    } catch (error) {
      message.className = 'message error';
      message.textContent = error.message;
    }
  });
}

if (localStorage.getItem('token')) {
  showWelcomeState('usuario activo');
}

bindTabs();
updateSystemStatus();
loadDashboardData();
