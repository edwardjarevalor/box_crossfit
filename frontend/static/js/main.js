document.addEventListener('DOMContentLoaded', async () => {
  const buildApiUrl = (path) => `${window.location.origin}${path}`;
  const routeByView = {
    root: '/frontend/root',
    admin: '/frontend/admin',
    coach: '/frontend/coach',
    athlete: '/frontend/athlete'
  };
  const loginForm = document.getElementById('loginForm');
  const message = document.getElementById('message');
  const requiredViewEl = document.getElementById('requiredView');
  const logoutBtn = document.getElementById('logoutBtn');

  const setMessage = (text, type = '') => {
    if (!message) return;
    message.className = `message ${type}`.trim();
    message.textContent = text;
  };

  const getStoredToken = () => localStorage.getItem('token') || '';

  const fetchNavigation = async (token) => {
    const response = await fetch(buildApiUrl('/auth/navigation'), {
      method: 'GET',
      headers: {
        Authorization: `Bearer ${token}`
      }
    });

    const payload = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(payload.error || 'Sesion invalida');
    }

    return payload;
  };

  const redirectByView = (view) => {
    const target = routeByView[view] || '/frontend';
    window.location.href = target;
  };

  const goToLoginWithError = (errorText) => {
    const encoded = encodeURIComponent(errorText || 'Debes iniciar sesion para continuar');
    window.location.href = `/frontend?error=${encoded}`;
  };

  const checkRoleGuard = async () => {
    if (!requiredViewEl) {
      return;
    }

    const requiredView = (requiredViewEl.dataset.view || '').trim();
    if (!requiredView) {
      return;
    }

    const token = getStoredToken();
    if (!token) {
      goToLoginWithError('Acceso bloqueado. Inicia sesion con tu contrasena.');
      return;
    }

    try {
      const navigation = await fetchNavigation(token);
      const currentView = (navigation.view || '').trim();
      if (currentView !== requiredView) {
        goToLoginWithError('No tienes permiso para esa vista.');
      }
    } catch (error) {
      localStorage.removeItem('token');
      goToLoginWithError(error.message || 'Tu sesion no es valida');
    }
  };

  await checkRoleGuard();

  if (logoutBtn) {
    logoutBtn.addEventListener('click', async () => {
      const token = getStoredToken();
      try {
        await fetch(buildApiUrl('/auth/logout'), {
          method: 'POST',
          headers: token ? { Authorization: `Bearer ${token}` } : {}
        });
      } catch (error) {
        console.error(error);
      } finally {
        localStorage.removeItem('token');
        window.location.href = '/frontend';
      }
    });
  }

  if (loginForm) {
    const queryParams = new URLSearchParams(window.location.search);
    const errorParam = queryParams.get('error');
    if (errorParam) {
      setMessage(errorParam, 'error');
    }

    // Evita que el navegador muestre usuario/contrasena restaurados desde el historial (bfcache)
    window.addEventListener('pageshow', () => loginForm.reset());

    loginForm.addEventListener('submit', async (event) => {
      event.preventDefault();
      const username = document.getElementById('username').value;
      const password = document.getElementById('password').value;

      setMessage('Conectando con el backend...');

      try {
        const response = await fetch(buildApiUrl('/auth/login'), {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ username, password })
        });

        const data = await response.json();
        if (!response.ok) throw new Error(data.error || 'No se pudo iniciar sesión');

        localStorage.setItem('token', data.token);
        const roleView = data.navigation?.view;

        if (!roleView || !routeByView[roleView]) {
          throw new Error('No se pudo resolver la vista para tu rol');
        }

        loginForm.reset();
        setMessage(`Sesion iniciada. Redirigiendo a ${roleView}...`, 'success');
        redirectByView(roleView);
      } catch (error) {
        setMessage(error.message, 'error');
      }
    });
  }

  if (document.getElementById('athleteCount')) {
    try {
      const response = await fetch(buildApiUrl('/frontend/dashboard-data'));
      const data = await response.json();
      document.getElementById('athleteCount').textContent = data.stats?.athletes ?? '--';
      document.getElementById('classCount').textContent = data.stats?.classes ?? '--';
      document.getElementById('membershipCount').textContent = data.stats?.memberships ?? '--';
      document.getElementById('paymentCount').textContent = data.stats?.payments ?? '--';

      const moduleList = document.getElementById('moduleList');
      if (moduleList) {
        moduleList.innerHTML = '';
        (data.modules || []).forEach((module) => {
          const item = document.createElement('li');
          item.textContent = `${module.name}: ${module.description}`;
          moduleList.appendChild(item);
        });
      }
    } catch (error) {
      console.error(error);
    }
  }
});
