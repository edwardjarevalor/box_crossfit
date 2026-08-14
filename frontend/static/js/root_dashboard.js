document.addEventListener('DOMContentLoaded', () => {
  if (!document.getElementById('boxesTable')) {
    return;
  }

  const state = {
    token: localStorage.getItem('token') || '',
    boxes: [],
    boxStatuses: [],
    users: [],
    adminRoleId: null
  };

  const feedbackEl = document.getElementById('rootFeedback');
  const authInfoEl = document.getElementById('rootAuthInfo');
  const confirmModalEl = document.getElementById('confirmModal');
  const confirmModalTextEl = document.getElementById('confirmModalText');
  const confirmAcceptEl = document.getElementById('confirmAccept');
  const confirmCancelEl = document.getElementById('confirmCancel');
  const editAdminModalEl = document.getElementById('editAdminModal');
  const editAdminFormEl = document.getElementById('editAdminForm');
  const editAdminModalMessageEl = document.getElementById('editAdminModalMessage');
  const cancelEditAdminEl = document.getElementById('cancelEditAdmin');
  let confirmResolver = null;

  const showMessage = (text, type = '') => {
    if (!feedbackEl) return;
    feedbackEl.className = `message ${type}`.trim();
    feedbackEl.textContent = text;
  };

  const showEditAdminModalMessage = (text, type = '') => {
    if (!editAdminModalMessageEl) return;
    editAdminModalMessageEl.className = `message ${type}`.trim();
    editAdminModalMessageEl.textContent = text;
  };

  const apiUrl = (path) => `${window.location.origin}${path}`;

  const authHeaders = () => ({
    Authorization: `Bearer ${state.token}`,
    'Content-Type': 'application/json'
  });

  const request = async (path, options = {}) => {
    if (!state.token) {
      throw new Error('No hay token. Inicia sesión primero en /frontend.');
    }

    const response = await fetch(apiUrl(path), {
      ...options,
      headers: {
        ...authHeaders(),
        ...(options.headers || {})
      }
    });

    const payload = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(payload.error || `Error ${response.status}`);
    }

    return payload;
  };

  const fillSelect = (el, items, idKey, labelKey) => {
    el.innerHTML = '';
    if (!items.length) {
      const option = document.createElement('option');
      option.textContent = 'Sin datos disponibles';
      option.value = '';
      el.appendChild(option);
      return;
    }

    items.forEach((item) => {
      const option = document.createElement('option');
      option.value = item[idKey];
      option.textContent = `${item[idKey]} - ${item[labelKey] || 'Sin nombre'}`;
      el.appendChild(option);
    });
  };

  const closeConfirmModal = (result) => {
    if (confirmModalEl) confirmModalEl.classList.add('hidden');
    if (confirmResolver) {
      confirmResolver(result);
      confirmResolver = null;
    }
  };

  const askConfirm = (message) => new Promise((resolve) => {
    confirmResolver = resolve;
    if (confirmModalTextEl) confirmModalTextEl.textContent = message;
    if (confirmModalEl) confirmModalEl.classList.remove('hidden');
  });

  const boxNameById = (idBox) => {
    const box = state.boxes.find((b) => b.id_box === idBox);
    return box ? box.name : `Box ${idBox}`;
  };

  const statusIdByName = (name) => {
    const status = state.boxStatuses.find((s) => (s.description || '').toLowerCase() === name);
    return status ? status.id_box_status : null;
  };

  const renderBoxes = () => {
    const tbody = document.querySelector('#boxesTable tbody');
    tbody.innerHTML = '';
    state.boxes.forEach((box) => {
      const status = state.boxStatuses.find((s) => s.id_box_status === box.id_status);
      const isActive = (status?.description || '').toLowerCase() === 'activo';
      const row = document.createElement('tr');
      row.innerHTML = `
        <td>${box.id_box}</td>
        <td>${box.name || ''}</td>
        <td>${status ? status.description : 'Sin estado'}</td>
        <td><button data-box-toggle="${box.id_box}" class="table-btn ${isActive ? 'danger' : ''}">${isActive ? 'Desactivar' : 'Activar'}</button></td>
      `;
      tbody.appendChild(row);
    });
  };

  const renderAdmins = () => {
    const tbody = document.querySelector('#adminsTable tbody');
    tbody.innerHTML = '';

    const admins = state.users.filter((user) => (user.role_name || '').toLowerCase() === 'admin');

    admins.forEach((user) => {
      const isActive = user.is_active !== false;
      const row = document.createElement('tr');
      row.innerHTML = `
        <td>${user.id_user}</td>
        <td>${user.username || ''}</td>
        <td>${user.email || ''}</td>
        <td>${boxNameById(user.id_box)}</td>
        <td>${isActive ? 'Activo' : 'Suspendido'}</td>
        <td>
          <button data-admin-edit="${user.id_user}" class="table-btn">Editar</button>
          <button data-admin-suspend="${user.id_user}" class="table-btn ${isActive ? 'danger' : ''}">${isActive ? 'Suspender' : 'Reactivar'}</button>
        </td>
      `;
      tbody.appendChild(row);
    });
  };

  const openEditAdminModal = (id) => {
    const user = state.users.find((item) => item.id_user === id);
    if (!user) return;

    fillSelect(document.getElementById('editAdminBox'), state.boxes, 'id_box', 'name');
    document.getElementById('editAdminId').value = String(user.id_user);
    document.getElementById('editAdminUsername').value = user.username || '';
    document.getElementById('editAdminEmail').value = user.email || '';
    document.getElementById('editAdminPassword').value = '';
    document.getElementById('editAdminPasswordConfirm').value = '';
    document.getElementById('editAdminBox').value = String(user.id_box || '');
    showEditAdminModalMessage('');
    if (editAdminModalEl) editAdminModalEl.classList.remove('hidden');
  };

  const closeEditAdminModal = () => {
    if (editAdminFormEl) editAdminFormEl.reset();
    showEditAdminModalMessage('');
    if (editAdminModalEl) editAdminModalEl.classList.add('hidden');
  };

  const refreshAll = async () => {
    const [me, roles, boxStatuses, boxes, users] = await Promise.all([
      request('/auth/me'),
      request('/roles'),
      request('/box-status'),
      request('/boxes'),
      request('/users')
    ]);

    const adminRole = roles.find((role) => (role.name || '').toLowerCase() === 'admin');
    state.adminRoleId = adminRole ? adminRole.id_role : null;

    state.boxStatuses = boxStatuses || [];
    state.boxes = boxes || [];
    state.users = (users || []).map((user) => {
      const role = roles.find((r) => r.id_role === user.id_role);
      return { ...user, role_name: role ? role.name : '' };
    });

    if (authInfoEl) {
      authInfoEl.textContent = `Conectado como ${me.user?.username || 'usuario'} (${me.role || 'sin rol'})`;
    }

    fillSelect(document.getElementById('boxStatus'), state.boxStatuses, 'id_box_status', 'description');
    fillSelect(document.getElementById('adminBox'), state.boxes, 'id_box', 'name');
    renderBoxes();
    renderAdmins();
  };

  const handleCreateBox = async (event) => {
    event.preventDefault();
    const payload = {
      name: document.getElementById('boxName').value.trim(),
      id_status: Number(document.getElementById('boxStatus').value)
    };

    await request('/boxes', { method: 'POST', body: JSON.stringify(payload) });

    document.getElementById('createBoxForm').reset();
    showMessage('Box creado correctamente.', 'success');
    await refreshAll();
  };

  const handleCreateAdmin = async (event) => {
    event.preventDefault();

    if (!state.adminRoleId) {
      showMessage('No se encontró el rol Admin en el catálogo de roles.', 'error');
      return;
    }

    const password = document.getElementById('adminPassword').value;
    const passwordConfirm = document.getElementById('adminPasswordConfirm').value;
    if (password !== passwordConfirm) {
      showMessage('El password y su confirmación no coinciden.', 'error');
      return;
    }

    const payload = {
      username: document.getElementById('adminUsername').value.trim(),
      email: document.getElementById('adminEmail').value.trim(),
      password,
      id_role: state.adminRoleId,
      id_box: Number(document.getElementById('adminBox').value)
    };

    await request('/users', { method: 'POST', body: JSON.stringify(payload) });

    document.getElementById('createAdminForm').reset();
    showMessage('Administrador creado correctamente.', 'success');
    await refreshAll();
  };

  const handleAdminsTableClick = async (event) => {
    const adminEdit = event.target.getAttribute('data-admin-edit');
    const adminSuspend = event.target.getAttribute('data-admin-suspend');

    if (adminEdit) {
      openEditAdminModal(Number(adminEdit));
      return;
    }

    if (adminSuspend) {
      const id = Number(adminSuspend);
      const user = state.users.find((item) => item.id_user === id);
      if (!user) return;

      const isActive = user.is_active !== false;
      const accepted = await askConfirm(`¿${isActive ? 'Suspender' : 'Reactivar'} al administrador "${user.username}"?`);
      if (!accepted) return;

      await request(`/users/${id}`, { method: 'PUT', body: JSON.stringify({ is_active: !isActive }) });
      showMessage(`Administrador ${isActive ? 'suspendido' : 'reactivado'} correctamente.`, 'success');
      await refreshAll();
    }
  };

  const handleEditAdminSubmit = async (event) => {
    event.preventDefault();

    const id = Number(document.getElementById('editAdminId').value);
    const payload = {
      username: document.getElementById('editAdminUsername').value.trim(),
      email: document.getElementById('editAdminEmail').value.trim(),
      id_box: Number(document.getElementById('editAdminBox').value)
    };

    const password = document.getElementById('editAdminPassword').value;
    const passwordConfirm = document.getElementById('editAdminPasswordConfirm').value;
    if (password) {
      if (password !== passwordConfirm) {
        showEditAdminModalMessage('El password y su confirmación no coinciden.', 'error');
        return;
      }
      payload.password = password;
    }

    try {
      await request(`/users/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
    } catch (error) {
      showEditAdminModalMessage(error.message, 'error');
      return;
    }

    showMessage('Administrador actualizado correctamente.', 'success');
    closeEditAdminModal();
    await refreshAll();
  };

  const handleBoxesTableClick = async (event) => {
    const boxToggle = event.target.getAttribute('data-box-toggle');
    if (!boxToggle) return;

    const id = Number(boxToggle);
    const box = state.boxes.find((b) => b.id_box === id);
    if (!box) return;

    const status = state.boxStatuses.find((s) => s.id_box_status === box.id_status);
    const isActive = (status?.description || '').toLowerCase() === 'activo';
    const targetStatusId = statusIdByName(isActive ? 'inactivo' : 'activo');
    if (!targetStatusId) {
      showMessage('No se encontró el estado destino en el catálogo box-status.', 'error');
      return;
    }

    const accepted = await askConfirm(`¿${isActive ? 'Desactivar' : 'Activar'} el box "${box.name}"?`);
    if (!accepted) return;

    await request(`/boxes/${id}`, { method: 'PUT', body: JSON.stringify({ id_status: targetStatusId }) });
    showMessage(`Box ${isActive ? 'desactivado' : 'activado'} correctamente.`, 'success');
    await refreshAll();
  };

  const bootstrap = async () => {
    if (!state.token) {
      if (authInfoEl) authInfoEl.textContent = 'No hay token activo. Inicia sesión en /frontend para usar esta pantalla.';
      showMessage('Acceso sin token. Inicia sesión primero.', 'error');
      return;
    }

    try {
      await refreshAll();
      showMessage('Datos cargados correctamente.', 'success');
    } catch (error) {
      showMessage(error.message, 'error');
    }
  };

  document.getElementById('createBoxForm').addEventListener('submit', async (event) => {
    try {
      await handleCreateBox(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('createAdminForm').addEventListener('submit', async (event) => {
    try {
      await handleCreateAdmin(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('adminsTable').addEventListener('click', async (event) => {
    try {
      await handleAdminsTableClick(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  if (editAdminFormEl) {
    editAdminFormEl.addEventListener('submit', async (event) => {
      try {
        await handleEditAdminSubmit(event);
      } catch (error) {
        showMessage(error.message, 'error');
      }
    });
  }

  if (cancelEditAdminEl) {
    cancelEditAdminEl.addEventListener('click', () => closeEditAdminModal());
  }

  document.getElementById('boxesTable').addEventListener('click', async (event) => {
    try {
      await handleBoxesTableClick(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  if (confirmAcceptEl) {
    confirmAcceptEl.addEventListener('click', () => closeConfirmModal(true));
  }
  if (confirmCancelEl) {
    confirmCancelEl.addEventListener('click', () => closeConfirmModal(false));
  }
  if (confirmModalEl) {
    confirmModalEl.addEventListener('click', (event) => {
      if (event.target === confirmModalEl) closeConfirmModal(false);
    });
  }

  bootstrap();
});
