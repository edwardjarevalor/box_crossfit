document.addEventListener('DOMContentLoaded', () => {
  const coachesTable = document.getElementById('coachesTable');
  if (!coachesTable) return;

  const state = { token: localStorage.getItem('token') || '', coaches: [], statuses: [], bloodTypes: [] };
  const feedbackEl = document.getElementById('coachAdminFeedback');
  const authInfoEl = document.getElementById('coachAdminAuthInfo');

  const showMessage = (text, type = '') => {
    feedbackEl.className = `message ${type}`.trim();
    feedbackEl.textContent = text;
  };

  const request = async (path, options = {}) => {
    if (!state.token) throw new Error('No hay token. Inicia sesión primero.');
    const response = await fetch(`${window.location.origin}${path}`, {
      ...options,
      headers: {
        Authorization: `Bearer ${state.token}`,
        'Content-Type': 'application/json',
        ...(options.headers || {})
      }
    });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(payload.error || `Error ${response.status}`);
    return payload;
  };

  const fillStatuses = () => {
    ['coachStatus', 'editCoachStatus'].forEach((id) => {
      const select = document.getElementById(id);
      select.innerHTML = '<option value="" disabled selected>Ingrese estatus</option>';
      state.statuses.forEach((status) => {
        const option = document.createElement('option');
        option.value = status.id_status_coach;
        option.textContent = status.description;
        select.appendChild(option);
      });
    });
  };

  const fillBloodTypes = () => {
    ['coachBlood', 'editCoachBlood'].forEach((id) => {
      const select = document.getElementById(id);
      select.innerHTML = '<option value="">Ingrese tipo de sangre</option>';
      state.bloodTypes.forEach((blood) => {
        const option = document.createElement('option');
        option.value = blood.id_blood;
        option.textContent = blood.description_blood;
        select.appendChild(option);
      });
    });
  };

  const statusName = (idStatus) => {
    const status = state.statuses.find((item) => item.id_status_coach === idStatus);
    return status ? status.description : 'Sin estatus';
  };

  const bloodName = (idBlood) => {
    const blood = state.bloodTypes.find((item) => item.id_blood === idBlood);
    return blood ? blood.description_blood : 'Sin dato';
  };

  const dateOnly = (value) => {
    if (!value) return '';
    const raw = String(value);
    if (raw.includes('T')) return raw.split('T')[0];
    if (raw.includes(' ')) return raw.split(' ')[0];
    return raw;
  };

  const renderCoaches = () => {
    const query = document.getElementById('coachesSearch').value.trim().toLowerCase();
    const coaches = state.coaches.filter((coach) => {
      const details = `${coach.first_name || ''} ${coach.last_name || ''} ${coach.cedula || ''} ${coach.email || ''}`.toLowerCase();
      return details.includes(query);
    });
    const tbody = coachesTable.querySelector('tbody');
    tbody.innerHTML = '';
    coaches.forEach((coach) => {
      const row = document.createElement('tr');
      row.innerHTML = `<td>${coach.id_coach}</td><td>${coach.first_name} ${coach.last_name}</td><td>${coach.cedula || ''}</td><td>${coach.email}</td><td>${coach.phone || ''}</td><td>${dateOnly(coach.birthdate)}</td><td>${bloodName(coach.id_blood)}</td><td>${statusName(coach.id_status)}</td><td><button type="button" class="table-btn" data-coach-id="${coach.id_coach}">Editar</button></td>`;
      tbody.appendChild(row);
    });
  };

  const refresh = async () => {
    const [me, statuses, bloodTypes, coaches] = await Promise.all([request('/auth/me'), request('/status-coaches'), request('/blood'), request('/coaches')]);
    state.statuses = statuses || [];
    state.bloodTypes = bloodTypes || [];
    state.coaches = coaches || [];
    authInfoEl.textContent = `Conectado como ${me.user?.username || 'usuario'} · Box: ${me.user?.box_name || 'sin asignar'}`;
    fillStatuses();
    fillBloodTypes();
    renderCoaches();
  };

  const payloadFrom = (editing = false) => {
    const prefix = editing ? 'editCoach' : 'coach';
    return {
      first_name: document.getElementById(`${prefix}FirstName`).value.trim(),
      last_name: document.getElementById(`${prefix}LastName`).value.trim(),
      cedula: document.getElementById(`${prefix}Cedula`).value.trim(),
      email: document.getElementById(`${prefix}Email`).value.trim(),
      phone: document.getElementById(`${prefix}Phone`).value.trim() || null,
      birthdate: document.getElementById(`${prefix}Birthdate`).value || null,
      id_blood: document.getElementById(`${prefix}Blood`).value ? Number(document.getElementById(`${prefix}Blood`).value) : null,
      id_status: Number(document.getElementById(`${prefix}Status`).value)
    };
  };

  document.getElementById('createCoachForm').addEventListener('submit', async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    try {
      await request('/coaches', { method: 'POST', body: JSON.stringify(payloadFrom()) });
      form.reset();
      await refresh();
      showMessage('Coach registrado correctamente.', 'success');
    } catch (error) { showMessage(error.message, 'error'); }
  });

  coachesTable.addEventListener('click', (event) => {
    const id = Number(event.target.getAttribute('data-coach-id'));
    if (!id) return;
    const coach = state.coaches.find((item) => item.id_coach === id);
    if (!coach) return;
    document.getElementById('editCoachSection').classList.remove('hidden');
    document.getElementById('editCoachId').value = String(id);
    document.getElementById('editCoachFirstName').value = coach.first_name || '';
    document.getElementById('editCoachLastName').value = coach.last_name || '';
    document.getElementById('editCoachCedula').value = coach.cedula || '';
    document.getElementById('editCoachEmail').value = coach.email || '';
    document.getElementById('editCoachPhone').value = coach.phone || '';
    document.getElementById('editCoachBirthdate').value = dateOnly(coach.birthdate);
    document.getElementById('editCoachBlood').value = coach.id_blood ? String(coach.id_blood) : '';
    document.getElementById('editCoachStatus').value = String(coach.id_status);
  });

  document.getElementById('editCoachForm').addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      const id = document.getElementById('editCoachId').value;
      await request(`/coaches/${id}`, { method: 'PUT', body: JSON.stringify(payloadFrom(true)) });
      document.getElementById('editCoachSection').classList.add('hidden');
      await refresh();
      showMessage('Coach actualizado correctamente.', 'success');
    } catch (error) { showMessage(error.message, 'error'); }
  });

  document.getElementById('cancelEditCoach').addEventListener('click', () => document.getElementById('editCoachSection').classList.add('hidden'));
  document.getElementById('coachesSearch').addEventListener('input', renderCoaches);

  refresh().then(() => showMessage('Datos cargados correctamente.', 'success')).catch((error) => showMessage(error.message, 'error'));
});