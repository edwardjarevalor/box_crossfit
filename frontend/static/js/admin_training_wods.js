document.addEventListener('DOMContentLoaded', () => {
  const wodTypesTable = document.getElementById('wodTypesTable');
  const wodsTable = document.getElementById('wodsTable');
  if (!wodTypesTable || !wodsTable) return;

  const state = {
    token: localStorage.getItem('token') || '',
    types: [], wods: [], editingTypeId: null, editingWodId: null,
    categories: [], exerciseTypes: [], patterns: [], progressions: [], exercises: [],
    categoryFilter: '', editingExerciseId: null,
  };
  const feedback = document.getElementById('trainingFeedback');
  const message = (text, kind = '') => { feedback.className = `message ${kind}`.trim(); feedback.textContent = text; };
  const normalize = (value) => String(value || '').trim().toLowerCase();
  const request = async (path, options = {}) => {
    if (!state.token) throw new Error('No hay token. Inicia sesión primero.');
    const response = await fetch(`${window.location.origin}${path}`, { ...options, headers: { Authorization: `Bearer ${state.token}`, 'Content-Type': 'application/json' } });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(payload.error || `Error ${response.status}`);
    return payload;
  };
  const typeName = (id) => state.types.find((item) => item.id_wod_type === id)?.name || 'Tipo no disponible';
  const fillTypes = () => { const select = document.getElementById('wodType'); select.innerHTML = '<option value="" disabled selected>Seleccione una opción</option>'; state.types.forEach((item) => { const option = document.createElement('option'); option.value = item.id_wod_type; option.textContent = item.name; select.appendChild(option); }); };
  const renderTypes = () => { const body = wodTypesTable.querySelector('tbody'); body.innerHTML = ''; state.types.forEach((item) => { const row = document.createElement('tr'); row.innerHTML = `<td>${item.name}</td><td>${item.description || ''}</td><td><button type="button" class="table-btn" data-type-edit="${item.id_wod_type}">Editar</button><button type="button" class="table-btn danger" data-type-delete="${item.id_wod_type}">Eliminar</button></td>`; body.appendChild(row); }); };
  const renderWods = () => { const body = wodsTable.querySelector('tbody'); body.innerHTML = ''; state.wods.forEach((item) => { const row = document.createElement('tr'); row.innerHTML = `<td>${item.name}</td><td>${typeName(item.id_wod_type)}</td><td>${item.description || ''}</td><td><button type="button" class="table-btn" data-wod-edit="${item.id_wod}">Editar</button><button type="button" class="table-btn danger" data-wod-delete="${item.id_wod}">Eliminar</button></td>`; body.appendChild(row); }); };
  const resetTypeForm = () => { state.editingTypeId = null; document.getElementById('wodTypeForm').reset(); document.getElementById('wodTypeFormTitle').textContent = 'Catálogo de tipos de WOD'; document.getElementById('wodTypeSubmit').textContent = 'Registrar tipo'; document.getElementById('cancelWodTypeEdit').classList.add('hidden'); };
  const resetWodForm = () => { state.editingWodId = null; document.getElementById('wodForm').reset(); document.getElementById('wodFormTitle').textContent = 'Registrar WOD'; document.getElementById('wodSubmit').textContent = 'Guardar WOD'; document.getElementById('cancelWodEdit').classList.add('hidden'); };

  // --- Catálogos de ejercicio (categoría, tipo, patrón, progresión) ---
  const catalogConfigs = [
    { key: 'categories', endpoint: '/exercise-categories', idField: 'id_category', tableId: 'categoriesTable', formId: 'categoryForm', nameId: 'categoryName', descId: 'categoryDescription', titleId: 'categoryFormTitle', submitId: 'categorySubmit', cancelId: 'cancelCategoryEdit', editingKey: 'editingCategoryId', newTitle: 'Nueva categoría de ejercicio', newSubmit: 'Registrar categoría', editLabel: 'Editar categoría', deleteConfirm: '¿Eliminar esta categoría?', deletedMsg: 'Categoría eliminada.', savedMsg: 'Categoría registrada.', updatedMsg: 'Categoría actualizada.' },
    { key: 'patterns', endpoint: '/movement-patterns', idField: 'id_pattern', tableId: 'patternsTable', formId: 'patternForm', nameId: 'patternName', descId: 'patternDescription', titleId: 'patternFormTitle', submitId: 'patternSubmit', cancelId: 'cancelPatternEdit', editingKey: 'editingPatternId', newTitle: 'Nuevo patrón de movimiento', newSubmit: 'Registrar patrón', editLabel: 'Editar patrón', deleteConfirm: '¿Eliminar este patrón?', deletedMsg: 'Patrón eliminado.', savedMsg: 'Patrón registrado.', updatedMsg: 'Patrón actualizado.' },
    { key: 'progressions', endpoint: '/progression-levels', idField: 'id_progression', tableId: 'progressionsTable', formId: 'progressionForm', nameId: 'progressionName', descId: 'progressionDescription', titleId: 'progressionFormTitle', submitId: 'progressionSubmit', cancelId: 'cancelProgressionEdit', editingKey: 'editingProgressionId', newTitle: 'Nuevo nivel de progresión', newSubmit: 'Registrar nivel', editLabel: 'Editar nivel', deleteConfirm: '¿Eliminar este nivel?', deletedMsg: 'Nivel eliminado.', savedMsg: 'Nivel registrado.', updatedMsg: 'Nivel actualizado.' },
  ];

  const resolveTypeIdFromCategoryId = async (categoryId) => {
    const category = state.categories.find((item) => Number(item.id_category) === Number(categoryId));
    if (!category) {
      throw new Error('Selecciona una categoría válida');
    }

    let typeRow = state.exerciseTypes.find((item) => normalize(item.name) === normalize(category.name));
    if (typeRow) {
      return Number(typeRow.id_type);
    }

    const created = await request('/exercise-types', {
      method: 'POST',
      body: JSON.stringify({
        name: category.name,
        description: category.description || 'Auto-generado desde categoría de ejercicio',
      }),
    });

    typeRow = created?.exercise_type || created;
    if (!typeRow || !typeRow.id_type) {
      throw new Error('No se pudo sincronizar el tipo de ejercicio con la categoría');
    }
    state.exerciseTypes.push(typeRow);
    return Number(typeRow.id_type);
  };

  const renderCatalogTable = (cfg) => {
    const body = document.getElementById(cfg.tableId).querySelector('tbody');
    body.innerHTML = '';
    state[cfg.key].forEach((item) => {
      const row = document.createElement('tr');
      row.innerHTML = `<td>${item.name}</td><td>${item.description || ''}</td><td><button type="button" class="table-btn" data-catalog="${cfg.key}" data-edit="${item[cfg.idField]}">Editar</button><button type="button" class="table-btn danger" data-catalog="${cfg.key}" data-delete="${item[cfg.idField]}">Eliminar</button></td>`;
      body.appendChild(row);
    });
  };

  const resetCatalogForm = (cfg) => {
    state[cfg.editingKey] = null;
    document.getElementById(cfg.formId).reset();
    document.getElementById(cfg.titleId).textContent = cfg.newTitle;
    document.getElementById(cfg.submitId).textContent = cfg.newSubmit;
    document.getElementById(cfg.cancelId).classList.add('hidden');
  };

  catalogConfigs.forEach((cfg) => {
    document.getElementById(cfg.formId).addEventListener('submit', async (event) => {
      event.preventDefault();
      try {
        const id = state[cfg.editingKey];
        const payload = {
          name: document.getElementById(cfg.nameId).value.trim(),
          description: document.getElementById(cfg.descId).value.trim() || null,
        };
        await request(id ? `${cfg.endpoint}/${id}` : cfg.endpoint, { method: id ? 'PUT' : 'POST', body: JSON.stringify(payload) });
        resetCatalogForm(cfg);
        await refresh();
        message(id ? cfg.updatedMsg : cfg.savedMsg, 'success');
      } catch (error) {
        message(error.message, 'error');
      }
    });
    document.getElementById(cfg.cancelId).addEventListener('click', () => resetCatalogForm(cfg));
    document.getElementById(cfg.tableId).addEventListener('click', async (event) => {
      const target = event.target;
      if (target.getAttribute('data-catalog') !== cfg.key) return;
      const editId = Number(target.getAttribute('data-edit'));
      if (editId) {
        const item = state[cfg.key].find((entry) => entry[cfg.idField] === editId);
        if (!item) return;
        document.getElementById(cfg.nameId).value = item.name;
        document.getElementById(cfg.descId).value = item.description || '';
        state[cfg.editingKey] = editId;
        document.getElementById(cfg.titleId).textContent = `${cfg.editLabel}: ${item.name}`;
        document.getElementById(cfg.submitId).textContent = 'Guardar cambios';
        document.getElementById(cfg.cancelId).classList.remove('hidden');
        return;
      }
      const deleteId = Number(target.getAttribute('data-delete'));
      if (deleteId && window.confirm(cfg.deleteConfirm)) {
        try {
          await request(`${cfg.endpoint}/${deleteId}`, { method: 'DELETE' });
          await refresh();
          message(cfg.deletedMsg, 'success');
        } catch (error) {
          message(error.message, 'error');
        }
      }
    });
  });

  // --- Ejercicios ---
  const fillSelect = (selectId, list, idField, placeholder) => {
    const select = document.getElementById(selectId);
    const current = select.value;
    select.innerHTML = `<option value="" disabled ${current ? '' : 'selected'}>${placeholder}</option>`;
    list.forEach((item) => { const option = document.createElement('option'); option.value = item[idField]; option.textContent = item.name; select.appendChild(option); });
    if (current) select.value = current;
  };
  const fillExerciseSelects = () => {
    fillSelect('exerciseCategory', state.categories, 'id_category', 'Seleccione una categoría');
    fillSelect('exercisePattern', state.patterns, 'id_pattern', 'Seleccione un patrón');
    fillSelect('exerciseProgression', state.progressions, 'id_progression', 'Seleccione un nivel');
  };
  const resetExerciseForm = () => {
    state.editingExerciseId = null;
    document.getElementById('exerciseForm').reset();
    document.getElementById('exerciseFormTitle').textContent = 'Nuevo ejercicio';
    document.getElementById('exerciseSubmit').textContent = 'Registrar ejercicio';
    document.getElementById('cancelExerciseEdit').classList.add('hidden');
  };
  document.getElementById('exerciseForm').addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      const id = state.editingExerciseId;
      const categoryId = Number(document.getElementById('exerciseCategory').value);
      const typeId = await resolveTypeIdFromCategoryId(categoryId);
      const payload = {
        name: document.getElementById('exerciseName').value.trim(),
        description: document.getElementById('exerciseDescription').value.trim() || null,
        id_category: categoryId,
        id_type: typeId,
        id_pattern: Number(document.getElementById('exercisePattern').value),
        id_progression: Number(document.getElementById('exerciseProgression').value),
      };
      await request(id ? `/exercises/${id}` : '/exercises', { method: id ? 'PUT' : 'POST', body: JSON.stringify(payload) });
      resetExerciseForm();
      await refresh();
      message(id ? 'Ejercicio actualizado.' : 'Ejercicio registrado.', 'success');
    } catch (error) {
      message(error.message, 'error');
    }
  });
  document.getElementById('cancelExerciseEdit').addEventListener('click', resetExerciseForm);

  const fillCategoryFilter = () => { const select = document.getElementById('exerciseCategoryFilter'); const current = state.categoryFilter; select.innerHTML = '<option value="">Seleccione una categoría</option>'; state.categories.forEach((item) => { const option = document.createElement('option'); option.value = item.id_category; option.textContent = item.name; select.appendChild(option); }); select.value = current; };
  const renderExercisesByCategory = () => {
    const container = document.getElementById('exercisesByCategory');
    container.innerHTML = '';
    if (!state.categoryFilter) { container.innerHTML = '<p class="muted-text">Selecciona una categoría para ver sus ejercicios.</p>'; return; }
    const category = state.categories.find((item) => String(item.id_category) === String(state.categoryFilter));
    const items = state.exercises.filter((item) => String(item.id_category) === String(state.categoryFilter));
    if (!items.length) { container.innerHTML = `<p class="muted-text">No hay ejercicios registrados en ${category ? category.name : 'esta categoría'}.</p>`; return; }
    const block = document.createElement('div');
    block.className = 'table-wrap';
    const rows = items.map((exercise) => `<tr><td>${exercise.name}</td><td>${exercise.description || ''}</td><td><button type="button" class="table-btn" data-exercise-edit="${exercise.id_exercise}">Editar</button><button type="button" class="table-btn danger" data-exercise-delete="${exercise.id_exercise}">Eliminar</button></td></tr>`).join('');
    block.innerHTML = `<h4>${category ? category.name : ''} (${items.length})</h4><table class="admin-table"><thead><tr><th>Nombre</th><th>Descripción</th><th>Acciones</th></tr></thead><tbody>${rows}</tbody></table>`;
    container.appendChild(block);
    block.querySelector('tbody').addEventListener('click', async (event) => {
      const editId = Number(event.target.getAttribute('data-exercise-edit'));
      if (editId) {
        const exercise = state.exercises.find((item) => item.id_exercise === editId);
        if (!exercise) return;
        document.getElementById('exerciseName').value = exercise.name;
        document.getElementById('exerciseDescription').value = exercise.description || '';
        document.getElementById('exerciseCategory').value = exercise.id_category;
        document.getElementById('exercisePattern').value = exercise.id_pattern;
        document.getElementById('exerciseProgression').value = exercise.id_progression;
        state.editingExerciseId = editId;
        document.getElementById('exerciseFormTitle').textContent = `Editar ejercicio: ${exercise.name}`;
        document.getElementById('exerciseSubmit').textContent = 'Guardar cambios';
        document.getElementById('cancelExerciseEdit').classList.remove('hidden');
        return;
      }
      const deleteId = Number(event.target.getAttribute('data-exercise-delete'));
      if (deleteId && window.confirm('¿Eliminar este ejercicio?')) {
        try {
          await request(`/exercises/${deleteId}`, { method: 'DELETE' });
          await refresh();
          message('Ejercicio eliminado.', 'success');
        } catch (error) {
          message(error.message, 'error');
        }
      }
    });
  };

  const refresh = async () => {
    const [me, types, wods, categories, exerciseTypes, patterns, progressions, exercises] = await Promise.all([
      request('/auth/me'), request('/wod-types'), request('/wods'),
      request('/exercise-categories'), request('/exercise-types'), request('/movement-patterns'), request('/progression-levels'),
      request('/exercises'),
    ]);
    Object.assign(state, {
      types: types || [], wods: wods || [],
      categories: categories || [], exerciseTypes: exerciseTypes || [], patterns: patterns || [], progressions: progressions || [],
      exercises: exercises || [],
    });
    document.getElementById('trainingAuthInfo').textContent = `Conectado como ${me.user?.username || 'usuario'} · Box: ${me.user?.box_name || 'sin asignar'}`;
    fillTypes(); renderTypes(); renderWods();
    catalogConfigs.forEach((cfg) => renderCatalogTable(cfg));
    fillExerciseSelects();
    fillCategoryFilter();
    renderExercisesByCategory();
  };

  document.getElementById('wodTypeForm').addEventListener('submit', async (event) => { event.preventDefault(); try { const id = state.editingTypeId; await request(id ? `/wod-types/${id}` : '/wod-types', { method: id ? 'PUT' : 'POST', body: JSON.stringify({ name: document.getElementById('wodTypeName').value.trim(), description: document.getElementById('wodTypeDescription').value.trim() || null }) }); resetTypeForm(); await refresh(); message(id ? 'Tipo de WOD actualizado.' : 'Tipo de WOD registrado.', 'success'); } catch (error) { message(error.message, 'error'); } });
  document.getElementById('wodForm').addEventListener('submit', async (event) => { event.preventDefault(); try { const id = state.editingWodId; await request(id ? `/wods/${id}` : '/wods', { method: id ? 'PUT' : 'POST', body: JSON.stringify({ name: document.getElementById('wodName').value.trim(), description: document.getElementById('wodDescription').value.trim() || null, id_wod_type: Number(document.getElementById('wodType').value) }) }); resetWodForm(); await refresh(); message(id ? 'WOD actualizado.' : 'WOD registrado.', 'success'); } catch (error) { message(error.message, 'error'); } });
  document.getElementById('cancelWodTypeEdit').addEventListener('click', resetTypeForm);
  document.getElementById('cancelWodEdit').addEventListener('click', resetWodForm);
  wodTypesTable.addEventListener('click', async (event) => { const editId = Number(event.target.getAttribute('data-type-edit')); if (editId) { const item = state.types.find((type) => type.id_wod_type === editId); document.getElementById('wodTypeName').value = item.name; document.getElementById('wodTypeDescription').value = item.description || ''; state.editingTypeId = editId; document.getElementById('wodTypeFormTitle').textContent = `Editar tipo: ${item.name}`; document.getElementById('wodTypeSubmit').textContent = 'Guardar cambios'; document.getElementById('cancelWodTypeEdit').classList.remove('hidden'); return; } const deleteId = Number(event.target.getAttribute('data-type-delete')); if (deleteId && window.confirm('¿Eliminar este tipo de WOD?')) { try { await request(`/wod-types/${deleteId}`, { method: 'DELETE' }); await refresh(); message('Tipo de WOD eliminado.', 'success'); } catch (error) { message(error.message, 'error'); } } });
  wodsTable.addEventListener('click', async (event) => { const editId = Number(event.target.getAttribute('data-wod-edit')); if (editId) { const item = state.wods.find((wod) => wod.id_wod === editId); document.getElementById('wodName').value = item.name; document.getElementById('wodDescription').value = item.description || ''; document.getElementById('wodType').value = item.id_wod_type; state.editingWodId = editId; document.getElementById('wodFormTitle').textContent = `Editar WOD: ${item.name}`; document.getElementById('wodSubmit').textContent = 'Guardar cambios'; document.getElementById('cancelWodEdit').classList.remove('hidden'); return; } const deleteId = Number(event.target.getAttribute('data-wod-delete')); if (deleteId && window.confirm('¿Eliminar este WOD?')) { try { await request(`/wods/${deleteId}`, { method: 'DELETE' }); await refresh(); message('WOD eliminado.', 'success'); } catch (error) { message(error.message, 'error'); } } });

  document.getElementById('exerciseCategoryFilter').addEventListener('change', (event) => { state.categoryFilter = event.target.value; renderExercisesByCategory(); });

  refresh().then(() => message('Datos cargados correctamente.', 'success')).catch((error) => message(error.message, 'error'));
});