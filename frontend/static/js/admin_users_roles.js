document.addEventListener('DOMContentLoaded', () => {
  if (!document.getElementById('usersTable')) {
    return;
  }

  const state = {
    token: localStorage.getItem('token') || '',
    roles: [],
    myBox: { id_box: null, box_name: '' },
    users: [],
    currentUserId: null,
    userQuery: '',
    userPage: 1,
    userPageSize: 10,
    userSortField: 'id_user',
    userSortDir: 'asc'
  };

  const feedbackEl = document.getElementById('adminFeedback');
  const authInfoEl = document.getElementById('adminAuthInfo');
  const confirmModalEl = document.getElementById('confirmModal');
  const confirmModalTextEl = document.getElementById('confirmModalText');
  const confirmAcceptEl = document.getElementById('confirmAccept');
  const confirmCancelEl = document.getElementById('confirmCancel');
  let confirmResolver = null;

  const showMessage = (text, type = '') => {
    if (!feedbackEl) return;
    feedbackEl.className = `message ${type}`.trim();
    feedbackEl.textContent = text;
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

  const paginate = (items, page, pageSize) => {
    const totalItems = items.length;
    const totalPages = Math.max(1, Math.ceil(totalItems / pageSize));
    const safePage = Math.min(Math.max(1, page), totalPages);
    const start = (safePage - 1) * pageSize;
    const pageItems = items.slice(start, start + pageSize);
    return {
      pageItems,
      totalItems,
      totalPages,
      safePage
    };
  };

  const setPageInfo = (infoEl, prevEl, nextEl, label, totalItems, page, totalPages) => {
    if (infoEl) {
      infoEl.textContent = `${label}: pagina ${page} de ${totalPages} (${totalItems} registros)`;
    }
    if (prevEl) {
      prevEl.disabled = page <= 1;
    }
    if (nextEl) {
      nextEl.disabled = page >= totalPages;
    }
  };

  const compareValues = (left, right, dir) => {
    const leftValue = left ?? '';
    const rightValue = right ?? '';

    if (typeof leftValue === 'number' && typeof rightValue === 'number') {
      return dir === 'asc' ? leftValue - rightValue : rightValue - leftValue;
    }

    const sortResult = String(leftValue).localeCompare(String(rightValue), 'es', { sensitivity: 'base' });
    return dir === 'asc' ? sortResult : -sortResult;
  };

  const filteredUsers = () => {
    const query = state.userQuery.trim().toLowerCase();
    if (!query) return state.users;

    return state.users.filter((user) => {
      const haystack = `${user.username || ''} ${user.email || ''}`.toLowerCase();
      return haystack.includes(query);
    });
  };

  const sortedUsers = () => {
    const items = [...filteredUsers()];
    return items.sort((a, b) => compareValues(a[state.userSortField], b[state.userSortField], state.userSortDir));
  };

  const updateSortButtonLabels = () => {
    document.querySelectorAll('.sort-btn').forEach((button) => {
      const table = button.getAttribute('data-sort-table');
      const field = button.getAttribute('data-sort-field');
      const baseLabel = button.textContent.replace(/[▲▼]/g, '').trim();
      let symbol = '';
      let active = false;

      if (table === 'users' && field === state.userSortField) {
        symbol = state.userSortDir === 'asc' ? ' ▲' : ' ▼';
        active = true;
      }

      button.textContent = `${baseLabel}${symbol}`;
      button.classList.toggle('active', active);
    });
  };

  const roleNameById = (idRole) => {
    const role = state.roles.find((r) => r.id_role === idRole);
    return role ? role.name : `Rol ${idRole}`;
  };

  const assignableRoles = () => state.roles.filter((role) => {
    const name = (role.name || '').toLowerCase();
    return name !== 'root';
  });

  const boxNameById = (idBox) => {
    if (idBox === state.myBox.id_box) {
      return state.myBox.box_name || `Box ${idBox}`;
    }
    return `Box ${idBox}`;
  };

  const renderUsers = () => {
    const tbody = document.querySelector('#usersTable tbody');
    tbody.innerHTML = '';

    const result = paginate(sortedUsers(), state.userPage, state.userPageSize);
    state.userPage = result.safePage;

    result.pageItems.forEach((user) => {
      const row = document.createElement('tr');
      const isAdminRole = (roleNameById(user.id_role) || '').toLowerCase() === 'admin';
      const isSelf = user.id_user === state.currentUserId;
      const isActive = user.is_active !== false;
      row.innerHTML = `
        <td>${user.id_user}</td>
        <td>${user.username || ''}</td>
        <td>${user.email || ''}</td>
        <td>${roleNameById(user.id_role)}</td>
        <td>${boxNameById(user.id_box)}</td>
        <td>${isActive ? 'Activo' : 'Suspendido'}</td>
        <td>
          <button data-user-edit="${user.id_user}" class="table-btn">Editar</button>
          ${isSelf ? '' : `<button data-user-suspend="${user.id_user}" data-suspend-action="${isActive ? 'suspend' : 'activate'}" class="table-btn${isActive ? ' danger' : ''}">${isActive ? 'Suspender' : 'Activar'}</button>`}
        </td>
      `;
      tbody.appendChild(row);
    });

    setPageInfo(
      document.getElementById('usersPageInfo'),
      document.getElementById('usersPrevPage'),
      document.getElementById('usersNextPage'),
      'Usuarios',
      result.totalItems,
      result.safePage,
      result.totalPages
    );
    updateSortButtonLabels();
  };

  const closeConfirmModal = (result) => {
    if (confirmModalEl) {
      confirmModalEl.classList.add('hidden');
    }
    if (confirmResolver) {
      confirmResolver(result);
      confirmResolver = null;
    }
  };

  const askConfirm = (message) => new Promise((resolve) => {
    confirmResolver = resolve;
    if (confirmModalTextEl) {
      confirmModalTextEl.textContent = message;
    }
    if (confirmModalEl) {
      confirmModalEl.classList.remove('hidden');
    }
  });

  const openEditUserPanel = (id) => {
    const user = state.users.find((item) => item.id_user === id);
    if (!user) {
      throw new Error('Usuario no encontrado en la tabla');
    }

    const section = document.getElementById('editUserSection');
    section.classList.remove('hidden');

    document.getElementById('editUserId').value = String(user.id_user);
    document.getElementById('editUsername').value = user.username || '';
    document.getElementById('editEmail').value = user.email || '';
    document.getElementById('editPassword').value = '';
    document.getElementById('editPasswordConfirm').value = '';
    document.getElementById('editUserRole').value = String(user.id_role || '');
  };

  const closeEditUserPanel = () => {
    document.getElementById('editUserForm').reset();
    document.getElementById('editUserSection').classList.add('hidden');
  };

  const refreshAll = async () => {
    const [me, roles, users] = await Promise.all([
      request('/auth/me'),
      request('/roles'),
      request('/users')
    ]);

    state.roles = roles || [];
    state.users = users || [];
    state.currentUserId = me.user?.id_user ?? null;
    state.myBox = {
      id_box: me.user?.id_box ?? null,
      box_name: me.user?.box_name || ''
    };

    if (authInfoEl) {
      authInfoEl.textContent = `Conectado como ${me.user?.username || 'usuario'} (${me.user?.role || 'sin rol'}) · Box: ${state.myBox.box_name || 'sin asignar'}`;
    }

    fillSelect(document.getElementById('userRole'), assignableRoles(), 'id_role', 'name');
    fillSelect(document.getElementById('editUserRole'), assignableRoles(), 'id_role', 'name');
    renderUsers();
  };

  const handleCreateUser = async (event) => {
    event.preventDefault();
    const password = document.getElementById('userPassword').value;
    const passwordConfirm = document.getElementById('userPasswordConfirm').value;

    if (password !== passwordConfirm) {
      showMessage('El password y su confirmacion no coinciden.', 'error');
      return;
    }

    const payload = {
      username: document.getElementById('userUsername').value.trim(),
      email: document.getElementById('userEmail').value.trim(),
      password,
      id_role: Number(document.getElementById('userRole').value)
    };

    await request('/users', {
      method: 'POST',
      body: JSON.stringify(payload)
    });

    document.getElementById('createUserForm').reset();
    showMessage('Usuario creado correctamente.', 'success');
    state.userPage = 1;
    await refreshAll();
  };

  const handleEditUser = async (event) => {
    event.preventDefault();
    const idUser = Number(document.getElementById('editUserId').value);
    const payload = {
      username: document.getElementById('editUsername').value.trim(),
      email: document.getElementById('editEmail').value.trim(),
      id_role: Number(document.getElementById('editUserRole').value)
    };

    const password = document.getElementById('editPassword').value;
    const passwordConfirm = document.getElementById('editPasswordConfirm').value;

    if (password || passwordConfirm) {
      if (password !== passwordConfirm) {
        showMessage('El password y su confirmacion no coinciden.', 'error');
        return;
      }
      payload.password = password;
    }

    await request(`/users/${idUser}`, {
      method: 'PUT',
      body: JSON.stringify(payload)
    });

    showMessage('Usuario actualizado correctamente.', 'success');
    closeEditUserPanel();
    await refreshAll();
  };

  const handleTableActions = async (event) => {
    const userSuspend = event.target.getAttribute('data-user-suspend');
    const userEdit = event.target.getAttribute('data-user-edit');

    if (userSuspend) {
      const id = Number(userSuspend);
      const action = event.target.getAttribute('data-suspend-action');
      const activate = action === 'activate';
      const message = activate
        ? `¿Activar de nuevo al usuario ${id}?`
        : `¿Suspender al usuario ${id}? No podrá iniciar sesión hasta que lo actives de nuevo.`;
      const accepted = await askConfirm(message);
      if (!accepted) return;
      await request(`/users/${id}`, {
        method: 'PUT',
        body: JSON.stringify({ is_active: activate })
      });
      showMessage(activate ? 'Usuario activado.' : 'Usuario suspendido.', 'success');
      await refreshAll();
      return;
    }

    if (userEdit) {
      const id = Number(userEdit);
      openEditUserPanel(id);
    }
  };

  const bootstrap = async () => {
    if (!state.token) {
      if (authInfoEl) {
        authInfoEl.textContent = 'No hay token activo. Inicia sesión en /frontend para usar esta pantalla.';
      }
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

  document.getElementById('createUserForm').addEventListener('submit', async (event) => {
    try {
      await handleCreateUser(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('usersTable').addEventListener('click', async (event) => {
    try {
      await handleTableActions(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('editUserForm').addEventListener('submit', async (event) => {
    try {
      await handleEditUser(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('cancelEditUser').addEventListener('click', () => {
    closeEditUserPanel();
  });

  document.getElementById('usersSearch').addEventListener('input', (event) => {
    state.userQuery = event.target.value;
    state.userPage = 1;
    renderUsers();
  });

  document.getElementById('usersPageSize').addEventListener('change', (event) => {
    state.userPageSize = Number(event.target.value);
    state.userPage = 1;
    renderUsers();
  });

  document.getElementById('usersPrevPage').addEventListener('click', () => {
    state.userPage = Math.max(1, state.userPage - 1);
    renderUsers();
  });

  document.getElementById('usersNextPage').addEventListener('click', () => {
    state.userPage += 1;
    renderUsers();
  });

  document.querySelectorAll('.sort-btn').forEach((button) => {
    button.addEventListener('click', () => {
      const table = button.getAttribute('data-sort-table');
      const field = button.getAttribute('data-sort-field');

      if (table === 'users') {
        if (state.userSortField === field) {
          state.userSortDir = state.userSortDir === 'asc' ? 'desc' : 'asc';
        } else {
          state.userSortField = field;
          state.userSortDir = 'asc';
        }
        state.userPage = 1;
        renderUsers();
      }
    });
  });

  if (confirmAcceptEl) {
    confirmAcceptEl.addEventListener('click', () => {
      closeConfirmModal(true);
    });
  }

  if (confirmCancelEl) {
    confirmCancelEl.addEventListener('click', () => {
      closeConfirmModal(false);
    });
  }

  if (confirmModalEl) {
    confirmModalEl.addEventListener('click', (event) => {
      if (event.target === confirmModalEl) {
        closeConfirmModal(false);
      }
    });
  }

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && confirmModalEl && !confirmModalEl.classList.contains('hidden')) {
      closeConfirmModal(false);
    }
  });

  bootstrap();
});
