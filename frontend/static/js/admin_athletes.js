document.addEventListener('DOMContentLoaded', () => {
  if (!document.getElementById('athletesTable')) {
    return;
  }

  const state = {
    token: localStorage.getItem('token') || '',
    myBox: { id_box: null, box_name: '' },
    statuses: [],
    bloodTypes: [],
    conditions: [],
    athletes: [],
    medicalConditions: [],
    medicalEvaluations: [],
    athleteQuery: '',
    athletePage: 1,
    athletePageSize: 10,
    athleteSortField: 'id_athlete',
    athleteSortDir: 'asc'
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

  const uploadPhotoIfSelected = async (fileInputEl) => {
    const file = fileInputEl && fileInputEl.files && fileInputEl.files[0];
    if (!file) return null;

    const formData = new FormData();
    formData.append('photo', file);

    const response = await fetch(apiUrl('/athletes/upload-photo'), {
      method: 'POST',
      headers: { Authorization: `Bearer ${state.token}` },
      body: formData
    });

    const payload = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(payload.error || `Error ${response.status}`);
    }

    return payload.photo_url;
  };

  const fillSelect = (el, items, idKey, labelKey, placeholder = '') => {
    if (!el) return;
    el.innerHTML = '';
    if (placeholder) {
      const option = document.createElement('option');
      option.value = '';
      option.textContent = placeholder;
      option.disabled = true;
      option.selected = true;
      option.defaultSelected = true;
      el.appendChild(option);
    }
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

  const fillMultiSelect = (el, items, idKey, labelKey) => {
    if (!el) return;
    el.innerHTML = '';
    if (!items.length) {
      const option = document.createElement('option');
      option.textContent = 'Sin datos disponibles';
      option.value = '';
      option.disabled = true;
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
    return { pageItems, totalItems, totalPages, safePage };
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

  const statusNameById = (idStatus) => {
    const status = state.statuses.find((s) => s.id_status_athlete === idStatus);
    if (!status) {
      return idStatus ? `Estatus ${idStatus}` : 'Sin estatus';
    }
    return status.description_status_athlete;
  };

  const bloodNameById = (idBlood) => {
    const blood = state.bloodTypes.find((b) => b.id_blood === idBlood);
    return blood ? blood.description_blood : (idBlood ? `Sangre ${idBlood}` : 'Sin dato');
  };

  const conditionNameById = (idCondition) => {
    const condition = state.conditions.find((c) => c.id_condition === idCondition);
    return condition ? condition.name : `Condición ${idCondition}`;
  };

  const athleteNameById = (idAthlete) => {
    const athlete = state.athletes.find((a) => a.id_athlete === idAthlete);
    return athlete ? `${athlete.first_name} ${athlete.last_name}` : `Atleta ${idAthlete}`;
  };

  // ---------- Atletas ----------

  const filteredAthletes = () => {
    const query = state.athleteQuery.trim().toLowerCase();
    if (!query) return state.athletes;

    return state.athletes.filter((athlete) => {
      const haystack = `${athlete.first_name || ''} ${athlete.last_name || ''} ${athlete.cedula || ''} ${athlete.email || ''}`.toLowerCase();
      return haystack.includes(query);
    });
  };

  const sortedAthletes = () => {
    const items = [...filteredAthletes()];
    return items.sort((a, b) => compareValues(a[state.athleteSortField], b[state.athleteSortField], state.athleteSortDir));
  };

  const updateSortButtonLabels = () => {
    document.querySelectorAll('.sort-btn').forEach((button) => {
      const table = button.getAttribute('data-sort-table');
      const field = button.getAttribute('data-sort-field');
      const baseLabel = button.textContent.replace(/[▲▼]/g, '').trim();
      let symbol = '';
      let active = false;

      if (table === 'athletes' && field === state.athleteSortField) {
        symbol = state.athleteSortDir === 'asc' ? ' ▲' : ' ▼';
        active = true;
      }

      button.textContent = `${baseLabel}${symbol}`;
      button.classList.toggle('active', active);
    });
  };

  const renderAthletes = () => {
    const tbody = document.querySelector('#athletesTable tbody');
    tbody.innerHTML = '';

    const result = paginate(sortedAthletes(), state.athletePage, state.athletePageSize);
    state.athletePage = result.safePage;

    result.pageItems.forEach((athlete) => {
      const row = document.createElement('tr');
      row.innerHTML = `
        <td>${athlete.id_athlete}</td>
        <td>${athlete.first_name || ''} ${athlete.last_name || ''}</td>
        <td>${athlete.cedula || ''}</td>
        <td>${athlete.email || ''}</td>
        <td>${athlete.phone || ''}</td>
        <td>${statusNameById(athlete.id_status)}</td>
        <td>${bloodNameById(athlete.id_blood)}</td>
        <td>
          <button data-athlete-edit="${athlete.id_athlete}" class="table-btn">Editar / cambiar estatus</button>
        </td>
      `;
      tbody.appendChild(row);
    });

    setPageInfo(
      document.getElementById('athletesPageInfo'),
      document.getElementById('athletesPrevPage'),
      document.getElementById('athletesNextPage'),
      'Atletas',
      result.totalItems,
      result.safePage,
      result.totalPages
    );
    updateSortButtonLabels();
  };

  const openEditAthletePanel = (id) => {
    const athlete = state.athletes.find((item) => item.id_athlete === id);
    if (!athlete) {
      throw new Error('Atleta no encontrado en la tabla');
    }

    document.getElementById('editAthleteSection').classList.remove('hidden');
    document.getElementById('editAthleteId').value = String(athlete.id_athlete);
    document.getElementById('editAthleteFirstName').value = athlete.first_name || '';
    document.getElementById('editAthleteLastName').value = athlete.last_name || '';
    document.getElementById('editAthleteCedula').value = athlete.cedula || '';
    document.getElementById('editAthleteEmail').value = athlete.email || '';
    document.getElementById('editAthletePhone').value = athlete.phone || '';
    document.getElementById('editAthletePhoto').value = '';
    document.getElementById('editAthletePhotoUrl').value = athlete.photo_url || '';
    const preview = document.getElementById('editAthletePhotoPreview');
    if (athlete.photo_url) {
      preview.src = athlete.photo_url;
      preview.classList.remove('hidden');
    } else {
      preview.src = '';
      preview.classList.add('hidden');
    }
    document.getElementById('editAthleteBirthdate').value = athlete.birthdate || '';
    document.getElementById('editAthleteHeight').value = athlete.height ?? '';
    document.getElementById('editAthleteWeight').value = athlete.weight ?? '';
    document.getElementById('editAthleteStatus').value = String(athlete.id_status || '');
    document.getElementById('editAthleteBlood').value = athlete.id_blood ? String(athlete.id_blood) : '';
  };

  const closeEditAthletePanel = () => {
    document.getElementById('editAthleteForm').reset();
    document.getElementById('editAthleteSection').classList.add('hidden');
  };

  const handleCreateAthlete = async (event) => {
    event.preventDefault();

    const photoUrl = await uploadPhotoIfSelected(document.getElementById('athletePhoto'));

    const payload = {
      first_name: document.getElementById('athleteFirstName').value.trim(),
      last_name: document.getElementById('athleteLastName').value.trim(),
      cedula: document.getElementById('athleteCedula').value.trim(),
      email: document.getElementById('athleteEmail').value.trim(),
      phone: document.getElementById('athletePhone').value.trim() || null,
      photo_url: photoUrl,
      birthdate: document.getElementById('athleteBirthdate').value || null,
      height: document.getElementById('athleteHeight').value ? Number(document.getElementById('athleteHeight').value) : null,
      weight: document.getElementById('athleteWeight').value ? Number(document.getElementById('athleteWeight').value) : null,
      id_status: Number(document.getElementById('athleteStatus').value),
      id_blood: document.getElementById('athleteBlood').value ? Number(document.getElementById('athleteBlood').value) : null
    };

    await request('/athletes', {
      method: 'POST',
      body: JSON.stringify(payload)
    });

    document.getElementById('createAthleteForm').reset();
    showMessage('Atleta registrado correctamente.', 'success');
    state.athletePage = 1;
    await refreshAll();
  };

  const handleEditAthlete = async (event) => {
    event.preventDefault();
    const idAthlete = Number(document.getElementById('editAthleteId').value);

    const uploadedPhotoUrl = await uploadPhotoIfSelected(document.getElementById('editAthletePhoto'));
    const photoUrl = uploadedPhotoUrl || document.getElementById('editAthletePhotoUrl').value.trim() || null;

    const payload = {
      first_name: document.getElementById('editAthleteFirstName').value.trim(),
      last_name: document.getElementById('editAthleteLastName').value.trim(),
      cedula: document.getElementById('editAthleteCedula').value.trim(),
      email: document.getElementById('editAthleteEmail').value.trim(),
      phone: document.getElementById('editAthletePhone').value.trim() || null,
      photo_url: photoUrl,
      birthdate: document.getElementById('editAthleteBirthdate').value || null,
      height: document.getElementById('editAthleteHeight').value ? Number(document.getElementById('editAthleteHeight').value) : null,
      weight: document.getElementById('editAthleteWeight').value ? Number(document.getElementById('editAthleteWeight').value) : null,
      id_status: Number(document.getElementById('editAthleteStatus').value),
      id_blood: document.getElementById('editAthleteBlood').value ? Number(document.getElementById('editAthleteBlood').value) : null
    };

    await request(`/athletes/${idAthlete}`, {
      method: 'PUT',
      body: JSON.stringify(payload)
    });

    showMessage('Atleta actualizado correctamente.', 'success');
    closeEditAthletePanel();
    await refreshAll();
  };

  // ---------- Catalogo: condiciones medicas ----------

  const renderCatalogConditionsTable = () => {
    const tbody = document.querySelector('#catalogConditionsTable tbody');
    tbody.innerHTML = '';
    state.conditions.forEach((condition) => {
      const row = document.createElement('tr');
      row.innerHTML = `
        <td>${condition.id_condition}</td>
        <td>${condition.name || ''}</td>
        <td>
          <button data-catalog-condition-edit="${condition.id_condition}" class="table-btn">Editar</button>
          <button data-catalog-condition-delete="${condition.id_condition}" class="table-btn danger">Eliminar</button>
        </td>
      `;
      tbody.appendChild(row);
    });
  };

  const handleCreateCatalogCondition = async (event) => {
    event.preventDefault();
    const payload = { name: document.getElementById('catalogConditionName').value.trim() };
    await request('/catalog-conditions', { method: 'POST', body: JSON.stringify(payload) });
    document.getElementById('createCatalogConditionForm').reset();
    showMessage('Condición agregada al catálogo.', 'success');
    await refreshAll();
  };

  const handleEditCatalogCondition = async (event) => {
    event.preventDefault();
    const id = Number(document.getElementById('editCatalogConditionId').value);
    const payload = { name: document.getElementById('editCatalogConditionName').value.trim() };
    await request(`/catalog-conditions/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
    showMessage('Condición actualizada.', 'success');
    document.getElementById('editCatalogConditionForm').reset();
    document.getElementById('editCatalogConditionSection').classList.add('hidden');
    await refreshAll();
  };

  // ---------- Condiciones medicas del atleta ----------

  const renderMedicalConditionsTable = () => {
    const tbody = document.querySelector('#medicalConditionsTable tbody');
    tbody.innerHTML = '';
    state.medicalConditions.forEach((item) => {
      const conditionLabels = (item.condition_ids || [])
        .map((conditionId) => conditionNameById(conditionId))
        .join(', ');
      const notesText = (item.conditions || [])
        .map((entry) => entry.notes)
        .filter((text) => text && text.trim())
        .join(' | ');
      const row = document.createElement('tr');
      row.innerHTML = `
        <td>${item.id_athlete}</td>
        <td>${athleteNameById(item.id_athlete)}</td>
        <td>${conditionLabels || 'Sin condiciones'}</td>
        <td>${notesText || ''}</td>
        <td>
          <button data-medical-condition-athlete-edit="${item.id_athlete}" class="table-btn">Editar registro</button>
          <button data-medical-condition-athlete-delete="${item.id_athlete}" class="table-btn danger">Eliminar registro</button>
        </td>
      `;
      tbody.appendChild(row);
    });
  };

  const handleCreateMedicalCondition = async (event) => {
    event.preventDefault();
    const conditionSelect = document.getElementById('medicalConditionCondition');
    const selectedConditionIds = Array.from(conditionSelect.selectedOptions)
      .map((option) => Number(option.value))
      .filter((value) => Number.isInteger(value));

    if (!selectedConditionIds.length) {
      throw new Error('Debes seleccionar al menos una condición médica');
    }

    const payload = {
      id_athlete: Number(document.getElementById('medicalConditionAthlete').value),
      id_conditions: selectedConditionIds,
      notes: document.getElementById('medicalConditionNotes').value.trim() || null
    };
    const result = await request('/medical-conditions', { method: 'POST', body: JSON.stringify(payload) });
    document.getElementById('createMedicalConditionForm').reset();
    const skipped = (result.skipped_condition_ids || []).length;
    const created = result.created_count ?? selectedConditionIds.length;
    showMessage(
      skipped
        ? `Condiciones asignadas: ${created}. Ya existían ${skipped} y se omitieron.`
        : `Condiciones asignadas: ${created}.`,
      'success'
    );
    await refreshAll();
  };

  const openEditMedicalConditionPanel = (idAthlete) => {
    const record = state.medicalConditions.find((item) => item.id_athlete === idAthlete);
    if (!record) {
      throw new Error('Registro de condiciones médicas no encontrado');
    }

    document.getElementById('editMedicalConditionSection').classList.remove('hidden');
    document.getElementById('editMedicalConditionAthleteId').value = String(idAthlete);
    document.getElementById('editMedicalConditionAthleteName').value = athleteNameById(idAthlete);

    const editConditionSelect = document.getElementById('editMedicalConditionCondition');
    fillMultiSelect(editConditionSelect, state.conditions, 'id_condition', 'name');
    const selectedIds = new Set(record.condition_ids || []);
    Array.from(editConditionSelect.options).forEach((option) => {
      option.selected = selectedIds.has(Number(option.value));
    });

    const firstNote = (record.conditions || []).find((entry) => entry.notes && entry.notes.trim());
    document.getElementById('editMedicalConditionNotes').value = firstNote ? firstNote.notes : '';
  };

  const closeEditMedicalConditionPanel = () => {
    document.getElementById('editMedicalConditionForm').reset();
    document.getElementById('editMedicalConditionSection').classList.add('hidden');
  };

  const handleEditMedicalCondition = async (event) => {
    event.preventDefault();
    const idAthlete = Number(document.getElementById('editMedicalConditionAthleteId').value);
    const selectedConditionIds = Array.from(document.getElementById('editMedicalConditionCondition').selectedOptions)
      .map((option) => Number(option.value))
      .filter((value) => Number.isInteger(value));

    if (!selectedConditionIds.length) {
      throw new Error('Debes seleccionar al menos una condición médica');
    }

    await request(`/medical-conditions/athlete/${idAthlete}`, {
      method: 'PUT',
      body: JSON.stringify({
        id_conditions: selectedConditionIds,
        notes: document.getElementById('editMedicalConditionNotes').value.trim() || null
      })
    });

    showMessage('Registro de condiciones médicas actualizado.', 'success');
    closeEditMedicalConditionPanel();
    await refreshAll();
  };

  // ---------- Evaluaciones medicas ----------

  const renderMedicalEvaluationsTable = () => {
    const tbody = document.querySelector('#medicalEvaluationsTable tbody');
    tbody.innerHTML = '';
    state.medicalEvaluations.forEach((item) => {
      const row = document.createElement('tr');
      row.innerHTML = `
        <td>${item.id_medical_evaluation}</td>
        <td>${athleteNameById(item.id_athlete)}</td>
        <td>${item.evaluation_date || ''}</td>
        <td>${item.evaluator || ''}</td>
        <td>${item.notes || ''}</td>
        <td>
          <button data-medical-evaluation-edit="${item.id_medical_evaluation}" class="table-btn">Editar</button>
          <button data-medical-evaluation-delete="${item.id_medical_evaluation}" class="table-btn danger">Eliminar</button>
        </td>
      `;
      tbody.appendChild(row);
    });
  };

  const openEditMedicalEvaluationPanel = (idMedicalEvaluation) => {
    const evaluation = state.medicalEvaluations.find((item) => item.id_medical_evaluation === idMedicalEvaluation);
    if (!evaluation) {
      throw new Error('Evaluación médica no encontrada');
    }

    document.getElementById('editMedicalEvaluationSection').classList.remove('hidden');
    document.getElementById('editMedicalEvaluationId').value = String(evaluation.id_medical_evaluation);
    document.getElementById('editMedicalEvaluationAthlete').value = String(evaluation.id_athlete || '');
    document.getElementById('editMedicalEvaluationDate').value = evaluation.evaluation_date || '';
    document.getElementById('editMedicalEvaluationEvaluator').value = evaluation.evaluator || '';
    document.getElementById('editMedicalEvaluationNotes').value = evaluation.notes || '';
  };

  const closeEditMedicalEvaluationPanel = () => {
    document.getElementById('editMedicalEvaluationForm').reset();
    document.getElementById('editMedicalEvaluationSection').classList.add('hidden');
  };

  const handleCreateMedicalEvaluation = async (event) => {
    event.preventDefault();
    const payload = {
      id_athlete: Number(document.getElementById('medicalEvaluationAthlete').value),
      evaluation_date: document.getElementById('medicalEvaluationDate').value,
      evaluator: document.getElementById('medicalEvaluationEvaluator').value.trim(),
      notes: document.getElementById('medicalEvaluationNotes').value.trim() || null
    };
    await request('/medical-evaluations', { method: 'POST', body: JSON.stringify(payload) });
    document.getElementById('createMedicalEvaluationForm').reset();
    showMessage('Evaluación médica registrada.', 'success');
    await refreshAll();
  };

  const handleEditMedicalEvaluation = async (event) => {
    event.preventDefault();
    const idMedicalEvaluation = Number(document.getElementById('editMedicalEvaluationId').value);
    const payload = {
      id_athlete: Number(document.getElementById('editMedicalEvaluationAthlete').value),
      evaluation_date: document.getElementById('editMedicalEvaluationDate').value,
      evaluator: document.getElementById('editMedicalEvaluationEvaluator').value.trim(),
      notes: document.getElementById('editMedicalEvaluationNotes').value.trim() || null
    };

    await request(`/medical-evaluations/${idMedicalEvaluation}`, {
      method: 'PUT',
      body: JSON.stringify(payload)
    });

    showMessage('Evaluación médica actualizada.', 'success');
    closeEditMedicalEvaluationPanel();
    await refreshAll();
  };

  // ---------- Carga general ----------

  const refreshAll = async () => {
    const [me, statuses, bloodTypes, conditions, athletes, medicalConditions, medicalEvaluations] = await Promise.all([
      request('/auth/me'),
      request('/status-athletes'),
      request('/blood'),
      request('/catalog-conditions'),
      request('/athletes'),
      request('/medical-conditions'),
      request('/medical-evaluations')
    ]);

    state.statuses = statuses || [];
    state.bloodTypes = bloodTypes || [];
    state.conditions = conditions || [];
    state.athletes = athletes || [];
    state.medicalConditions = medicalConditions || [];
    state.medicalEvaluations = medicalEvaluations || [];
    state.myBox = {
      id_box: me.user?.id_box ?? null,
      box_name: me.user?.box_name || ''
    };

    if (authInfoEl) {
      authInfoEl.textContent = `Conectado como ${me.user?.username || 'usuario'} (${me.user?.role || 'sin rol'}) · Box: ${state.myBox.box_name || 'sin asignar'}`;
    }

    fillSelect(document.getElementById('athleteStatus'), state.statuses, 'id_status_athlete', 'description_status_athlete', 'Ingrese estatus');
    fillSelect(document.getElementById('editAthleteStatus'), state.statuses, 'id_status_athlete', 'description_status_athlete', 'Ingrese estatus');
    fillSelect(document.getElementById('athleteBlood'), state.bloodTypes, 'id_blood', 'description_blood', 'Ingrese tipo de sangre');
    fillSelect(document.getElementById('editAthleteBlood'), state.bloodTypes, 'id_blood', 'description_blood', 'Ingrese tipo de sangre');
    fillSelect(document.getElementById('medicalConditionAthlete'), state.athletes, 'id_athlete', 'first_name');
    fillMultiSelect(document.getElementById('medicalConditionCondition'), state.conditions, 'id_condition', 'name');
    fillSelect(document.getElementById('medicalEvaluationAthlete'), state.athletes, 'id_athlete', 'first_name');
    fillSelect(document.getElementById('editMedicalEvaluationAthlete'), state.athletes, 'id_athlete', 'first_name');

    renderAthletes();
    renderCatalogConditionsTable();
    renderMedicalConditionsTable();
    renderMedicalEvaluationsTable();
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

  // ---------- Listeners ----------

  document.getElementById('createAthleteForm').addEventListener('submit', async (event) => {
    try {
      await handleCreateAthlete(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('editAthleteForm').addEventListener('submit', async (event) => {
    try {
      await handleEditAthlete(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('recalculateStatusBtn').addEventListener('click', async () => {
    try {
      const result = await request('/athletes/recalculate-status', { method: 'POST' });
      showMessage(`Estatus recalculados. Atletas actualizados: ${result.updated}`, 'success');
      await refreshAll();
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('cancelEditAthlete').addEventListener('click', () => {
    closeEditAthletePanel();
  });

  document.getElementById('athletesTable').addEventListener('click', (event) => {
    const athleteEdit = event.target.getAttribute('data-athlete-edit');
    if (athleteEdit) {
      try {
        openEditAthletePanel(Number(athleteEdit));
      } catch (error) {
        showMessage(error.message, 'error');
      }
    }
  });

  document.getElementById('athletesSearch').addEventListener('input', (event) => {
    state.athleteQuery = event.target.value;
    state.athletePage = 1;
    renderAthletes();
  });

  document.getElementById('athletesPageSize').addEventListener('change', (event) => {
    state.athletePageSize = Number(event.target.value);
    state.athletePage = 1;
    renderAthletes();
  });

  document.getElementById('athletesPrevPage').addEventListener('click', () => {
    state.athletePage = Math.max(1, state.athletePage - 1);
    renderAthletes();
  });

  document.getElementById('athletesNextPage').addEventListener('click', () => {
    state.athletePage += 1;
    renderAthletes();
  });

  document.querySelectorAll('.sort-btn').forEach((button) => {
    button.addEventListener('click', () => {
      const table = button.getAttribute('data-sort-table');
      const field = button.getAttribute('data-sort-field');

      if (table === 'athletes') {
        if (state.athleteSortField === field) {
          state.athleteSortDir = state.athleteSortDir === 'asc' ? 'desc' : 'asc';
        } else {
          state.athleteSortField = field;
          state.athleteSortDir = 'asc';
        }
        state.athletePage = 1;
        renderAthletes();
      }
    });
  });

  document.getElementById('createCatalogConditionForm').addEventListener('submit', async (event) => {
    try {
      await handleCreateCatalogCondition(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('editCatalogConditionForm').addEventListener('submit', async (event) => {
    try {
      await handleEditCatalogCondition(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('cancelEditCatalogCondition').addEventListener('click', () => {
    document.getElementById('editCatalogConditionForm').reset();
    document.getElementById('editCatalogConditionSection').classList.add('hidden');
  });

  document.getElementById('catalogConditionsTable').addEventListener('click', async (event) => {
    const editId = event.target.getAttribute('data-catalog-condition-edit');
    const deleteId = event.target.getAttribute('data-catalog-condition-delete');

    try {
      if (editId) {
        const condition = state.conditions.find((c) => c.id_condition === Number(editId));
        if (!condition) return;
        document.getElementById('editCatalogConditionSection').classList.remove('hidden');
        document.getElementById('editCatalogConditionId').value = String(condition.id_condition);
        document.getElementById('editCatalogConditionName').value = condition.name || '';
      }

      if (deleteId) {
        const accepted = await askConfirm(`¿Eliminar la condición ${deleteId} del catálogo?`);
        if (!accepted) return;
        await request(`/catalog-conditions/${deleteId}`, { method: 'DELETE' });
        showMessage('Condición eliminada del catálogo.', 'success');
        await refreshAll();
      }
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('createMedicalConditionForm').addEventListener('submit', async (event) => {
    try {
      await handleCreateMedicalCondition(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('editMedicalConditionForm').addEventListener('submit', async (event) => {
    try {
      await handleEditMedicalCondition(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('cancelEditMedicalCondition').addEventListener('click', () => {
    closeEditMedicalConditionPanel();
  });

  document.getElementById('medicalConditionsTable').addEventListener('click', async (event) => {
    const athleteEditId = event.target.getAttribute('data-medical-condition-athlete-edit');
    const athleteDeleteId = event.target.getAttribute('data-medical-condition-athlete-delete');

    try {
      if (athleteEditId) {
        openEditMedicalConditionPanel(Number(athleteEditId));
        return;
      }

      if (!athleteDeleteId) return;
      const accepted = await askConfirm(`¿Eliminar todo el registro de condiciones médicas del atleta ${athleteDeleteId}?`);
      if (!accepted) return;
      await request(`/medical-conditions/athlete/${athleteDeleteId}`, { method: 'DELETE' });
      showMessage('Registro de condiciones médicas eliminado.', 'success');
      await refreshAll();
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('createMedicalEvaluationForm').addEventListener('submit', async (event) => {
    try {
      await handleCreateMedicalEvaluation(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('editMedicalEvaluationForm').addEventListener('submit', async (event) => {
    try {
      await handleEditMedicalEvaluation(event);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });

  document.getElementById('cancelEditMedicalEvaluation').addEventListener('click', () => {
    closeEditMedicalEvaluationPanel();
  });

  document.getElementById('medicalEvaluationsTable').addEventListener('click', async (event) => {
    const editId = event.target.getAttribute('data-medical-evaluation-edit');
    const deleteId = event.target.getAttribute('data-medical-evaluation-delete');

    try {
      if (editId) {
        openEditMedicalEvaluationPanel(Number(editId));
        return;
      }

      if (!deleteId) return;
      const accepted = await askConfirm(`¿Eliminar la evaluación médica ${deleteId}?`);
      if (!accepted) return;
      await request(`/medical-evaluations/${deleteId}`, { method: 'DELETE' });
      showMessage('Evaluación médica eliminada.', 'success');
      await refreshAll();
    } catch (error) {
      showMessage(error.message, 'error');
    }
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
