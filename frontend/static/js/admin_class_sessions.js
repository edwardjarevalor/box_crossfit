document.addEventListener('DOMContentLoaded', () => {
  const scheduleSelect = document.getElementById('sessionSchedule');
  if (!scheduleSelect) return;

  const feedback = document.getElementById('sessionFeedback');
  const message = (text, kind = '') => { feedback.className = `message ${kind}`.trim(); feedback.textContent = text; };

  const state = {
    token: localStorage.getItem('token') || '',
    schedules: [], classes: [], coaches: [], weekdays: [],
    exercises: [],
    blocks: { warmup: [], strength: [], skill: [], wod: [], complementary: [], cooldown: [] },
    blockExercises: { warmup: [], strength: [], skill: [], wod: [], complementary: [], cooldown: [] },
    currentSession: null,
    sessions: [],
  };

  const blockConfigs = [
    { key: 'warmup', linkField: 'id_warmup', pk: 'id_warmup', blockEndpoint: '/warmups', exerciseEndpoint: '/warmup-exercises', exercisePk: 'id_warmup_exercise', canCreate: true, label: 'Warm-Up' },
    { key: 'strength', linkField: 'id_strength', pk: 'id_strength', blockEndpoint: '/strengths', exerciseEndpoint: '/strength-exercises', exercisePk: 'id_strength_exercise', canCreate: true, label: 'Strength' },
    { key: 'skill', linkField: 'id_skill', pk: 'id_skill', blockEndpoint: '/skills', exerciseEndpoint: '/skill-exercises', exercisePk: 'id_skill_exercise', canCreate: true, label: 'Skill' },
    { key: 'wod', linkField: 'id_wod', pk: 'id_wod', blockEndpoint: '/wods', exerciseEndpoint: '/wod-exercises', exercisePk: 'id_wod_exercise', canCreate: false, label: 'WOD' },
    { key: 'complementary', linkField: 'id_complementary', pk: 'id_complementary', blockEndpoint: '/complementary', exerciseEndpoint: '/complementary-exercises', exercisePk: 'id_complementary_exercise', canCreate: true, label: 'Complementario' },
    { key: 'cooldown', linkField: 'id_cooldown', pk: 'id_cooldown', blockEndpoint: '/cooldowns', exerciseEndpoint: '/cooldown-exercises', exercisePk: 'id_cooldown_exercise', canCreate: true, label: 'Cool Down' },
  ];

  const request = async (path, options = {}) => {
    if (!state.token) throw new Error('No hay token. Inicia sesión primero.');
    const response = await fetch(`${window.location.origin}${path}`, { ...options, headers: { Authorization: `Bearer ${state.token}`, 'Content-Type': 'application/json' } });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(payload.error || `Error ${response.status}`);
    return payload;
  };

  const exerciseName = (id) => state.exercises.find((item) => item.id_exercise === id)?.name || 'Ejercicio no disponible';
  const className = (id) => state.classes.find((item) => item.id_class === id)?.name || 'Clase';
  const weekdayName = (id) => state.weekdays.find((item) => item.id_weekday === id)?.name || '';
  const coachName = (id) => {
    const coach = state.coaches.find((item) => item.id_coach === id);
    return coach ? `${coach.first_name} ${coach.last_name}` : 'Coach';
  };
  const normalized = (value) => String(value || '').trim().toLowerCase();
  const weekdayRank = (weekdayId) => {
    const name = normalized(weekdayName(weekdayId));
    const ranks = {
      lunes: 1,
      monday: 1,
      martes: 2,
      tuesday: 2,
      miercoles: 3,
      miércoles: 3,
      wednesday: 3,
      jueves: 4,
      thursday: 4,
      viernes: 5,
      friday: 5,
      sabado: 6,
      sábado: 6,
      saturday: 6,
      domingo: 7,
      sunday: 7,
    };
    return ranks[name] || 99;
  };
  const compareSchedules = (a, b) => {
    const classCmp = normalized(className(a.id_class)).localeCompare(normalized(className(b.id_class)));
    if (classCmp !== 0) return classCmp;

    const weekdayCmp = weekdayRank(a.id_weekday) - weekdayRank(b.id_weekday);
    if (weekdayCmp !== 0) return weekdayCmp;

    const startCmp = normalized(a.start_time).localeCompare(normalized(b.start_time));
    if (startCmp !== 0) return startCmp;

    const endCmp = normalized(a.end_time).localeCompare(normalized(b.end_time));
    if (endCmp !== 0) return endCmp;

    return normalized(coachName(a.id_coach)).localeCompare(normalized(coachName(b.id_coach)));
  };
  const blockName = (key, id) => {
    if (!id) return '—';
    const item = state.blocks[key].find((entry) => entry[blockConfigs.find((c) => c.key === key).pk] === id);
    return item ? item.name : '—';
  };

  const scheduleLabel = (schedule) => `${className(schedule.id_class)} · ${weekdayName(schedule.id_weekday)} · ${schedule.start_time}-${schedule.end_time} · ${coachName(schedule.id_coach)}`;

  const fillScheduleSelect = () => {
    scheduleSelect.innerHTML = '<option value="" disabled selected>Seleccione un horario</option>';
    [...state.schedules].sort(compareSchedules).forEach((schedule) => {
      const option = document.createElement('option');
      option.value = schedule.id_schedule;
      option.textContent = scheduleLabel(schedule);
      scheduleSelect.appendChild(option);
    });
  };

  const fillBlockSelect = (cfg) => {
    const select = document.getElementById(`blockSelect_${cfg.key}`);
    const current = select.value;
    select.innerHTML = '<option value="">Ninguno</option>';
    state.blocks[cfg.key].forEach((item) => {
      const option = document.createElement('option');
      option.value = item[cfg.pk];
      option.textContent = item.name;
      select.appendChild(option);
    });
    if (current) select.value = current;
  };

  const fillExerciseSelect = (cfg) => {
    const select = document.querySelector(`[data-exercise-select="${cfg.key}"]`);
    select.innerHTML = '<option value="" disabled selected>Seleccione un ejercicio</option>';
    state.exercises.forEach((item) => {
      const option = document.createElement('option');
      option.value = item.id_exercise;
      option.textContent = item.name;
      select.appendChild(option);
    });
  };

  const renderBlockExercises = (cfg) => {
    const body = document.getElementById(`blockExercisesTable_${cfg.key}`).querySelector('tbody');
    body.innerHTML = '';
    const hasDistance = ['warmup', 'wod', 'complementary', 'cooldown'].includes(cfg.key);
    state.blockExercises[cfg.key].forEach((item) => {
      const row = document.createElement('tr');
      row.innerHTML = hasDistance
        ? `<td>${exerciseName(item.id_exercise)}</td><td>${item.reps ?? ''}</td><td>${item.rounds ?? ''}</td><td>${item.time || ''}</td><td>${item.distance || ''}</td><td>${item.weight || ''}</td><td><button type="button" class="table-btn danger" data-block-key="${cfg.key}" data-delete-exercise="${item[cfg.exercisePk]}">Eliminar</button></td>`
        : `<td>${exerciseName(item.id_exercise)}</td><td>${item.reps ?? ''}</td><td>${item.rounds ?? ''}</td><td>${item.time || ''}</td><td>${item.weight || ''}</td><td><button type="button" class="table-btn danger" data-block-key="${cfg.key}" data-delete-exercise="${item[cfg.exercisePk]}">Eliminar</button></td>`;
      body.appendChild(row);
    });
  };

  const loadBlockExercises = async (cfg) => {
    const select = document.getElementById(`blockSelect_${cfg.key}`);
    const blockId = select.value;
    if (!blockId) {
      state.blockExercises[cfg.key] = [];
      renderBlockExercises(cfg);
      return;
    }
    const items = await request(`${cfg.exerciseEndpoint}?${cfg.linkField}=${blockId}`);
    state.blockExercises[cfg.key] = items || [];
    renderBlockExercises(cfg);
  };

  blockConfigs.forEach((cfg) => {
    document.getElementById(`blockSelect_${cfg.key}`).addEventListener('change', async () => {
      try {
        await loadBlockExercises(cfg);
      } catch (error) {
        message(error.message, 'error');
      }
    });

    const createBtn = document.querySelector(`[data-create-block="${cfg.key}"]`);
    if (createBtn) {
      createBtn.addEventListener('click', async () => {
        try {
          const input = document.getElementById(`blockNewName_${cfg.key}`);
          const name = input.value.trim();
          if (!name) throw new Error('Indica un nombre para el nuevo bloque');
          const response = await request(cfg.blockEndpoint, { method: 'POST', body: JSON.stringify({ name }) });
          const newItem = response[Object.keys(response).find((k) => k !== 'message')];
          state.blocks[cfg.key].push(newItem);
          fillBlockSelect(cfg);
          document.getElementById(`blockSelect_${cfg.key}`).value = newItem[cfg.pk];
          input.value = '';
          await loadBlockExercises(cfg);
          message(`Bloque de ${cfg.label} creado.`, 'success');
        } catch (error) {
          message(error.message, 'error');
        }
      });
    }

    const editBtn = document.querySelector(`[data-edit-block="${cfg.key}"]`);
    if (editBtn) {
      editBtn.addEventListener('click', async () => {
        try {
          const select = document.getElementById(`blockSelect_${cfg.key}`);
          const blockId = Number(select.value);
          if (!blockId) throw new Error(`Selecciona un bloque de ${cfg.label} para editar`);

          const current = state.blocks[cfg.key].find((item) => Number(item[cfg.pk]) === blockId);
          const currentName = current?.name || '';
          const newName = window.prompt(`Nuevo nombre para ${cfg.label}:`, currentName);
          if (newName === null) return;

          const trimmed = newName.trim();
          if (!trimmed) throw new Error('El nombre no puede quedar vacío');

          await request(`${cfg.blockEndpoint}/${blockId}`, {
            method: 'PUT',
            body: JSON.stringify({ name: trimmed }),
          });

          const blocks = await request(cfg.blockEndpoint);
          state.blocks[cfg.key] = blocks || [];
          fillBlockSelect(cfg);
          select.value = String(blockId);
          message(`Bloque de ${cfg.label} actualizado.`, 'success');
        } catch (error) {
          message(error.message, 'error');
        }
      });
    }

    const deleteBtn = document.querySelector(`[data-delete-block="${cfg.key}"]`);
    if (deleteBtn) {
      deleteBtn.addEventListener('click', async () => {
        try {
          const select = document.getElementById(`blockSelect_${cfg.key}`);
          const blockId = Number(select.value);
          if (!blockId) throw new Error(`Selecciona un bloque de ${cfg.label} para eliminar`);

          if (!window.confirm(`¿Eliminar el bloque de ${cfg.label} seleccionado?`)) return;

          await request(`${cfg.blockEndpoint}/${blockId}`, { method: 'DELETE' });

          const blocks = await request(cfg.blockEndpoint);
          state.blocks[cfg.key] = blocks || [];
          fillBlockSelect(cfg);
          select.value = '';
          state.blockExercises[cfg.key] = [];
          renderBlockExercises(cfg);
          message(`Bloque de ${cfg.label} eliminado.`, 'success');
        } catch (error) {
          message(error.message, 'error');
        }
      });
    }

    document.querySelector(`[data-exercise-form="${cfg.key}"]`).addEventListener('submit', async (event) => {
      event.preventDefault();
      try {
        const blockId = document.getElementById(`blockSelect_${cfg.key}`).value;
        if (!blockId) throw new Error(`Selecciona o crea un bloque de ${cfg.label} primero`);
        const form = event.target;
        const idExercise = Number(form.querySelector('[data-exercise-select]').value);
        const reps = form.querySelector('[data-field="reps"]').value;
        const rounds = form.querySelector('[data-field="rounds"]').value;
        const time = form.querySelector('[data-field="time"]').value.trim();
        const distanceInput = form.querySelector('[data-field="distance"]');
        const distance = distanceInput ? distanceInput.value.trim() : '';
        const weight = form.querySelector('[data-field="weight"]').value.trim();
        const payload = {
          [cfg.linkField]: Number(blockId),
          id_exercise: idExercise,
          reps: reps ? Number(reps) : null,
          rounds: rounds ? Number(rounds) : null,
          time: time || null,
          distance: distance || null,
          weight: weight || null,
        };
        await request(cfg.exerciseEndpoint, { method: 'POST', body: JSON.stringify(payload) });
        form.reset();
        await loadBlockExercises(cfg);
        message('Ejercicio agregado al bloque.', 'success');
      } catch (error) {
        message(error.message, 'error');
      }
    });

    document.getElementById(`blockExercisesTable_${cfg.key}`).addEventListener('click', async (event) => {
      const deleteId = Number(event.target.getAttribute('data-delete-exercise'));
      if (!deleteId) return;
      if (!window.confirm('¿Eliminar este ejercicio del bloque?')) return;
      try {
        await request(`${cfg.exerciseEndpoint}/${deleteId}`, { method: 'DELETE' });
        await loadBlockExercises(cfg);
        message('Ejercicio eliminado del bloque.', 'success');
      } catch (error) {
        message(error.message, 'error');
      }
    });
  });

  const resetBlocksSelection = () => {
    blockConfigs.forEach((cfg) => {
      document.getElementById(`blockSelect_${cfg.key}`).value = '';
      state.blockExercises[cfg.key] = [];
      renderBlockExercises(cfg);
    });
    document.getElementById('sessionNotes').value = '';
  };

  const setSessionFormMode = (editing, session = null) => {
    const saveBtn = document.getElementById('saveSessionBtn');
    const formTitle = document.querySelector('#classSessionForm').closest('section').querySelector('h3');
    if (editing) {
      if (saveBtn) saveBtn.textContent = 'Actualizar sesión';
      if (formTitle) formTitle.textContent = '8. Editar sesión de clase';
      if (session) {
        document.getElementById('sessionStatusInfo').textContent = `Editando sesión #${session.id_class_session} del ${session.date}.`;
      }
      return;
    }

    if (saveBtn) saveBtn.textContent = 'Guardar sesión';
    if (formTitle) formTitle.textContent = '8. Guardar sesión de clase';
  };

  const applySessionToForm = async (session) => {
    state.currentSession = session;
    blockConfigs.forEach((cfg) => {
      const select = document.getElementById(`blockSelect_${cfg.key}`);
      select.value = session[cfg.linkField] || '';
    });
    document.getElementById('sessionNotes').value = session.notes || '';
    document.getElementById('deleteSessionBtn').classList.remove('hidden');
    setSessionFormMode(true, session);
    await Promise.all(blockConfigs.map((cfg) => loadBlockExercises(cfg)));
  };

  const renderSessionsTable = () => {
    const body = document.getElementById('classSessionsTable').querySelector('tbody');
    body.innerHTML = '';
    const sortedSessions = [...state.sessions].sort((left, right) => {
      const leftSchedule = state.schedules.find((item) => item.id_schedule === left.id_schedule);
      const rightSchedule = state.schedules.find((item) => item.id_schedule === right.id_schedule);
      if (leftSchedule && rightSchedule) {
        const scheduleCmp = compareSchedules(leftSchedule, rightSchedule);
        if (scheduleCmp !== 0) return scheduleCmp;
      }
      if (left.date !== right.date) {
        return normalized(left.date).localeCompare(normalized(right.date));
      }
      return Number(left.id_class_session) - Number(right.id_class_session);
    });

    sortedSessions.forEach((session) => {
      const schedule = state.schedules.find((item) => item.id_schedule === session.id_schedule);
      const sessionScheduleLabel = schedule ? scheduleLabel(schedule) : `Horario #${session.id_schedule}`;
      const row = document.createElement('tr');
      row.innerHTML = `<td>${session.date}</td><td>${sessionScheduleLabel}</td><td>${blockName('warmup', session.id_warmup)}</td><td>${blockName('strength', session.id_strength)}</td><td>${blockName('skill', session.id_skill)}</td><td>${blockName('wod', session.id_wod)}</td><td>${blockName('complementary', session.id_complementary)}</td><td>${blockName('cooldown', session.id_cooldown)}</td><td><button type="button" class="table-btn" data-session-edit="${session.id_class_session}">Editar</button><button type="button" class="table-btn danger" data-session-delete="${session.id_class_session}">Eliminar</button></td>`;
      body.appendChild(row);
    });
  };

  const loadSessions = async () => {
    state.sessions = await request('/class-sessions') || [];
    renderSessionsTable();
  };

  document.getElementById('classSessionsTable').addEventListener('click', async (event) => {
    const editId = Number(event.target.getAttribute('data-session-edit'));
    if (editId) {
      const session = state.sessions.find((item) => item.id_class_session === editId);
      if (!session) return;
      scheduleSelect.value = session.id_schedule;
      document.getElementById('sessionDate').value = session.date;
      await applySessionToForm(session);
      document.getElementById('sessionStatusInfo').textContent = `Editando sesión del ${session.date}.`;
      return;
    }
    const deleteId = Number(event.target.getAttribute('data-session-delete'));
    if (deleteId && window.confirm('¿Eliminar esta sesión de clase?')) {
      try {
        await request(`/class-sessions/${deleteId}`, { method: 'DELETE' });
        if (state.currentSession && state.currentSession.id_class_session === deleteId) {
          state.currentSession = null;
          resetBlocksSelection();
          document.getElementById('deleteSessionBtn').classList.add('hidden');
        }
        await loadSessions();
        message('Sesión eliminada.', 'success');
      } catch (error) {
        message(error.message, 'error');
      }
    }
  });

  document.getElementById('scheduleSelectForm').addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      const idSchedule = scheduleSelect.value;
      const date = document.getElementById('sessionDate').value;
      if (!idSchedule || !date) throw new Error('Selecciona un horario y una fecha');

      await loadSessions();
      const found = state.sessions.find((item) => item.id_schedule === Number(idSchedule) && item.date === date);
      if (found) {
        await applySessionToForm(found);
        document.getElementById('sessionStatusInfo').textContent = `Sesión existente cargada para el ${date}. Puedes editarla y guardar cambios.`;
      } else {
        state.currentSession = null;
        resetBlocksSelection();
        document.getElementById('deleteSessionBtn').classList.add('hidden');
        setSessionFormMode(false);
        document.getElementById('sessionStatusInfo').textContent = `No hay sesión registrada para el ${date}. Se creará una nueva al guardar.`;
      }
    } catch (error) {
      message(error.message, 'error');
    }
  });

  document.getElementById('classSessionForm').addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      const idSchedule = scheduleSelect.value;
      const date = document.getElementById('sessionDate').value;
      if (!idSchedule || !date) throw new Error('Selecciona un horario y una fecha antes de guardar');

      const payload = { id_schedule: Number(idSchedule), date, notes: document.getElementById('sessionNotes').value.trim() || null };
      blockConfigs.forEach((cfg) => {
        const value = document.getElementById(`blockSelect_${cfg.key}`).value;
        payload[cfg.linkField] = value ? Number(value) : null;
      });

      const id = state.currentSession?.id_class_session;
      const response = await request(id ? `/class-sessions/${id}` : '/class-sessions', { method: id ? 'PUT' : 'POST', body: JSON.stringify(payload) });
      state.currentSession = response.class_session;
      document.getElementById('deleteSessionBtn').classList.remove('hidden');
      setSessionFormMode(true, state.currentSession);
      await loadSessions();
      message(id ? 'Sesión de clase actualizada.' : 'Sesión de clase creada.', 'success');
    } catch (error) {
      message(error.message, 'error');
    }
  });

  document.getElementById('deleteSessionBtn').addEventListener('click', async () => {
    if (!state.currentSession) return;
    if (!window.confirm('¿Eliminar esta sesión de clase?')) return;
    try {
      await request(`/class-sessions/${state.currentSession.id_class_session}`, { method: 'DELETE' });
      state.currentSession = null;
      resetBlocksSelection();
      document.getElementById('deleteSessionBtn').classList.add('hidden');
      setSessionFormMode(false);
      await loadSessions();
      message('Sesión eliminada.', 'success');
    } catch (error) {
      message(error.message, 'error');
    }
  });

  const refresh = async () => {
    const [me, schedules, classes, coaches, weekdays, exercises, warmups, strengths, skills, wods, complementary, cooldowns] = await Promise.all([
      request('/auth/me'), request('/schedules'), request('/classes'), request('/coaches'), request('/weekdays'), request('/exercises'),
      request('/warmups'), request('/strengths'), request('/skills'), request('/wods'), request('/complementary'), request('/cooldowns'),
    ]);
    Object.assign(state, {
      schedules: schedules || [], classes: classes || [], coaches: coaches || [], weekdays: weekdays || [], exercises: exercises || [],
    });
    state.blocks = {
      warmup: warmups || [], strength: strengths || [], skill: skills || [], wod: wods || [], complementary: complementary || [], cooldown: cooldowns || [],
    };
    document.getElementById('sessionAuthInfo').textContent = `Conectado como ${me.user?.username || 'usuario'} · Box: ${me.user?.box_name || 'sin asignar'}`;
    fillScheduleSelect();
    blockConfigs.forEach((cfg) => { fillBlockSelect(cfg); fillExerciseSelect(cfg); });
  };

  refresh()
    .then(async () => {
      setSessionFormMode(false);
      await loadSessions();
      message('Datos cargados correctamente.', 'success');
    })
    .catch((error) => message(error.message, 'error'));
});
