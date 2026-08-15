document.addEventListener('DOMContentLoaded', () => {
  const classesTable = document.getElementById('classesTable');
  if (!classesTable) return;

  const TIME_SLOTS = [
    { start: '06:00', end: '07:00', label: '6:00 AM - 7:00 AM' },
    { start: '07:00', end: '08:00', label: '7:00 AM - 8:00 AM' },
    { start: '08:00', end: '09:00', label: '8:00 AM - 9:00 AM' },
    { start: '09:00', end: '10:00', label: '9:00 AM - 10:00 AM' },
    { start: '10:00', end: '11:00', label: '10:00 AM - 11:00 AM' },
    { start: '11:00', end: '12:00', label: '11:00 AM - 12:00 M' },
    { start: '12:00', end: '13:00', label: '12:00 M - 1:00 PM' },
    { start: '13:00', end: '14:00', label: '1:00 PM - 2:00 PM' },
    { start: '14:00', end: '15:00', label: '2:00 PM - 3:00 PM' },
    { start: '15:00', end: '16:00', label: '3:00 PM - 4:00 PM' },
    { start: '16:00', end: '17:00', label: '4:00 PM - 5:00 PM' },
    { start: '17:00', end: '18:00', label: '5:00 PM - 6:00 PM' },
    { start: '18:00', end: '19:00', label: '6:00 PM - 7:00 PM' },
    { start: '19:00', end: '20:00', label: '7:00 PM - 8:00 PM' },
    { start: '20:00', end: '21:00', label: '8:00 PM - 9:00 PM' }
  ];

  const state = { token: localStorage.getItem('token') || '', coaches: [], classes: [], schedules: [], weekdays: [], statuses: [] };
  const feedbackEl = document.getElementById('classesFeedback');
  const authInfoEl = document.getElementById('classesAuthInfo');
  const scheduleBatchPreviewEl = document.getElementById('scheduleBatchPreview');
  const createScheduleSubmitEl = document.querySelector('#createScheduleForm button[type="submit"]');
  const editScheduleGroupPreviewEl = document.getElementById('editScheduleGroupPreview');

  const showMessage = (text, type = '') => { feedbackEl.className = `message ${type}`.trim(); feedbackEl.textContent = text; };
  const request = async (path, options = {}) => {
    if (!state.token) throw new Error('No hay token. Inicia sesión primero.');
    const response = await fetch(`${window.location.origin}${path}`, { ...options, headers: { Authorization: `Bearer ${state.token}`, 'Content-Type': 'application/json', ...(options.headers || {}) } });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(payload.error || `Error ${response.status}`);
    return payload;
  };
  const fillSelect = (ids, items, idKey, label) => ids.forEach((id) => {
    const select = document.getElementById(id);
    if (!select) return;
    select.innerHTML = '<option value="" disabled selected>Seleccione una opción</option>';
    items.forEach((item) => { const option = document.createElement('option'); option.value = item[idKey]; option.textContent = label(item); select.appendChild(option); });
  });
  const renderCoachChecklist = (containerId, checkboxDataAttr) => {
    const container = document.getElementById(containerId);
    if (!container) return;
    container.innerHTML = '';
    if (!state.coaches.length) {
      container.innerHTML = '<span class="muted-text">Sin coaches disponibles</span>';
      return;
    }
    state.coaches.forEach((coach) => {
      const itemId = `${containerId}_coach_${coach.id_coach}`;
      const wrapper = document.createElement('label');
      wrapper.className = 'checkbox-item';
      wrapper.setAttribute('for', itemId);
      wrapper.innerHTML = `<input id="${itemId}" type="checkbox" value="${coach.id_coach}" ${checkboxDataAttr} /> ${coach.first_name} ${coach.last_name}`;
      container.appendChild(wrapper);
    });
  };

  const renderTimeSlotChecklist = (containerId, checkboxDataAttr, slots) => {
    const container = document.getElementById(containerId);
    if (!container) return;
    container.innerHTML = '';
    slots.forEach((slot) => {
      const slotValue = `${slot.start}|${slot.end}`;
      const itemId = `scheduleTimeCheck_${slot.start.replace(':', '')}_${slot.end.replace(':', '')}`;
      const wrapper = document.createElement('label');
      wrapper.className = 'checkbox-item';
      wrapper.setAttribute('for', itemId);
      wrapper.innerHTML = `<input id="${itemId}" type="checkbox" value="${slotValue}" ${checkboxDataAttr} /> ${slot.label}`;
      container.appendChild(wrapper);
    });
  };
  const className = (id) => state.classes.find((item) => item.id_class === id)?.name || 'Clase no disponible';
  const coachName = (id) => { const coach = state.coaches.find((item) => item.id_coach === id); return coach ? `${coach.first_name} ${coach.last_name}` : 'Coach no disponible'; };
  const weekdayName = (id) => state.weekdays.find((item) => item.id_weekday === id)?.name || '';
  const statusName = (id) => state.statuses.find((item) => item.id_status_class === id)?.description || '';
  const normalizeTime = (value) => (value || '').slice(0, 5);

  const selectedCount = (selector) => document.querySelectorAll(selector + ':checked').length;

  const updateScheduleBatchPreview = () => {
    const morningCombos = selectedCount('[data-schedule-morning-coach-check]') * selectedCount('[data-schedule-morning-time-check]');
    const noonCombos = selectedCount('[data-schedule-noon-coach-check]') * selectedCount('[data-schedule-noon-time-check]');
    const eveningCombos = selectedCount('[data-schedule-evening-coach-check]') * selectedCount('[data-schedule-evening-time-check]');
    const total = morningCombos + noonCombos + eveningCombos;

    if (scheduleBatchPreviewEl) {
      scheduleBatchPreviewEl.textContent = `Se crearán ${total} horario(s). Mañana: ${morningCombos}, Mediodía: ${noonCombos}, Tarde/Noche: ${eveningCombos}.`;
    }
    if (createScheduleSubmitEl) {
      createScheduleSubmitEl.textContent = `Asignar ${total} horario(s)`;
    }
  };

  const updateEditGroupBatchPreview = () => {
    const morningCombos = selectedCount('[data-edit-schedule-morning-coach-check]') * selectedCount('[data-edit-schedule-morning-time-check]');
    const noonCombos = selectedCount('[data-edit-schedule-noon-coach-check]') * selectedCount('[data-edit-schedule-noon-time-check]');
    const eveningCombos = selectedCount('[data-edit-schedule-evening-coach-check]') * selectedCount('[data-edit-schedule-evening-time-check]');
    const total = morningCombos + noonCombos + eveningCombos;

    if (editScheduleGroupPreviewEl) {
      editScheduleGroupPreviewEl.textContent = `Se actualizarán ${total} horario(s). Mañana: ${morningCombos}, Mediodía: ${noonCombos}, Tarde/Noche: ${eveningCombos}.`;
    }
  };

  const refresh = async () => {
    const [me, coaches, classes, schedules, weekdays, statuses] = await Promise.all([request('/auth/me'), request('/coaches'), request('/classes'), request('/schedules'), request('/weekdays'), request('/status-classes')]);
    state.coaches = coaches || []; state.classes = classes || []; state.schedules = schedules || []; state.weekdays = weekdays || []; state.statuses = statuses || [];
    authInfoEl.textContent = `Conectado como ${me.user?.username || 'usuario'} · Box: ${me.user?.box_name || 'sin asignar'}`;
    fillSelect(['scheduleClass'], state.classes, 'id_class', (item) => item.name);
    fillSelect(['scheduleWeekday'], state.weekdays, 'id_weekday', (item) => item.name);
    fillSelect(['scheduleStatus'], state.statuses, 'id_status_class', (item) => item.description);

    const morningSlots = TIME_SLOTS.filter((slot) => Number(slot.start.split(':')[0]) < 12);
    const noonSlots = TIME_SLOTS.filter((slot) => {
      const hour = Number(slot.start.split(':')[0]);
      return hour >= 12 && hour < 14;
    });
    const eveningSlots = TIME_SLOTS.filter((slot) => Number(slot.start.split(':')[0]) >= 14);

    renderCoachChecklist('scheduleMorningCoachChecklist', 'data-schedule-morning-coach-check');
    renderCoachChecklist('scheduleNoonCoachChecklist', 'data-schedule-noon-coach-check');
    renderCoachChecklist('scheduleEveningCoachChecklist', 'data-schedule-evening-coach-check');
    renderCoachChecklist('editScheduleMorningCoachChecklist', 'data-edit-schedule-morning-coach-check');
    renderCoachChecklist('editScheduleNoonCoachChecklist', 'data-edit-schedule-noon-coach-check');
    renderCoachChecklist('editScheduleEveningCoachChecklist', 'data-edit-schedule-evening-coach-check');
    renderTimeSlotChecklist('scheduleMorningTimeChecklist', 'data-schedule-morning-time-check', morningSlots);
    renderTimeSlotChecklist('scheduleNoonTimeChecklist', 'data-schedule-noon-time-check', noonSlots);
    renderTimeSlotChecklist('scheduleEveningTimeChecklist', 'data-schedule-evening-time-check', eveningSlots);
    renderTimeSlotChecklist('editScheduleMorningTimeChecklist', 'data-edit-schedule-morning-time-check', morningSlots);
    renderTimeSlotChecklist('editScheduleNoonTimeChecklist', 'data-edit-schedule-noon-time-check', noonSlots);
    renderTimeSlotChecklist('editScheduleEveningTimeChecklist', 'data-edit-schedule-evening-time-check', eveningSlots);
    fillSelect(['editScheduleGroupStatus'], state.statuses, 'id_status_class', (item) => item.description);
    updateScheduleBatchPreview();
    updateEditGroupBatchPreview();
    renderClasses(); renderSchedules();
  };
  const renderClasses = () => {
    const query = document.getElementById('classesSearch').value.trim().toLowerCase();
    const tbody = classesTable.querySelector('tbody'); tbody.innerHTML = '';
    state.classes.filter((item) => item.name.toLowerCase().includes(query)).forEach((item) => {
      const row = document.createElement('tr');
      row.innerHTML = `<td>${item.id_class}</td><td>${item.name}</td><td>${item.capacity}</td><td><button type="button" class="table-btn" data-class-edit="${item.id_class}">Editar</button><button type="button" class="table-btn danger" data-class-delete="${item.id_class}">Eliminar</button></td>`;
      tbody.appendChild(row);
    });
  };
  const renderSchedules = () => {
    const tbody = document.querySelector('#schedulesTable tbody');
    tbody.innerHTML = '';

    const grouped = new Map();
    state.schedules.forEach((item) => {
      const key = `${item.id_class}__${item.id_weekday}`;
      if (!grouped.has(key)) {
        grouped.set(key, {
          id_class: item.id_class,
          id_weekday: item.id_weekday,
          items: []
        });
      }
      grouped.get(key).items.push(item);
    });

    Array.from(grouped.values()).forEach((group) => {
      group.items.sort((a, b) => normalizeTime(a.start_time).localeCompare(normalizeTime(b.start_time)));

      const statusText = Array.from(new Set(group.items.map((entry) => statusName(entry.id_status)).filter(Boolean))).join(', ');
      const slotsHtml = group.items
        .map((entry) => `<div>${normalizeTime(entry.start_time)} - ${normalizeTime(entry.end_time)} · ${coachName(entry.id_coach)}</div>`)
        .join('');
      const statusId = group.items[0]?.id_status || '';

      const row = document.createElement('tr');
      row.innerHTML = `
        <td>${className(group.id_class)}</td>
        <td>${weekdayName(group.id_weekday)}</td>
        <td>${slotsHtml}</td>
        <td>${statusText || ''}</td>
        <td>
          <div><button type="button" class="table-btn" data-schedule-group-edit="${group.id_class}|${group.id_weekday}|${statusId}">Editar grupo</button></div>
          <div><button type="button" class="table-btn danger" data-schedule-group-delete="${group.id_class}|${group.id_weekday}">Eliminar grupo</button></div>
        </td>
      `;
      tbody.appendChild(row);
    });
  };
  const classPayload = (editing = false) => {
    const prefix = editing ? 'editClass' : 'class';
    return { name: document.getElementById(`${prefix}Name`).value.trim(), capacity: Number(document.getElementById(`${prefix}Capacity`).value) };
  };
  const buildSegmentPayloads = (segmentName, coachSelector, slotSelector, basePayload) => {
    const coachIds = Array.from(document.querySelectorAll(coachSelector + ':checked'))
      .map((item) => Number(item.value))
      .filter((value) => Number.isInteger(value));
    const slots = Array.from(document.querySelectorAll(slotSelector + ':checked'))
      .map((item) => String(item.value).split('|'))
      .filter((parts) => parts.length === 2);

    if (!coachIds.length && !slots.length) {
      return [];
    }
    if (!coachIds.length || !slots.length) {
      throw new Error(`Completa la selección de coaches y horarios para el segmento ${segmentName}`);
    }

    const payloads = [];
    coachIds.forEach((coachId) => {
      slots.forEach(([start, end]) => {
        payloads.push({
          ...basePayload,
          id_coach: coachId,
          start_time: start,
          end_time: end
        });
      });
    });
    return payloads;
  };

  const createScheduleBatchPayloads = () => {
    const classId = Number(document.getElementById('scheduleClass').value);
    const weekdayId = Number(document.getElementById('scheduleWeekday').value);
    const statusId = Number(document.getElementById('scheduleStatus').value);
    const basePayload = {
      id_class: classId,
      id_weekday: weekdayId,
      id_status: statusId
    };

    const morningPayloads = buildSegmentPayloads(
      'mañana',
      '[data-schedule-morning-coach-check]',
      '[data-schedule-morning-time-check]',
      basePayload
    );
    const noonPayloads = buildSegmentPayloads(
      'mediodía',
      '[data-schedule-noon-coach-check]',
      '[data-schedule-noon-time-check]',
      basePayload
    );
    const eveningPayloads = buildSegmentPayloads(
      'tarde/noche',
      '[data-schedule-evening-coach-check]',
      '[data-schedule-evening-time-check]',
      basePayload
    );

    const payloads = [...morningPayloads, ...noonPayloads, ...eveningPayloads];
    if (!payloads.length) {
      throw new Error('Selecciona al menos un coach y un horario en alguno de los segmentos');
    }
    return payloads;
  };

  const createEditGroupBatchPayloads = () => {
    const classId = Number(document.getElementById('editScheduleGroupClassId').value);
    const weekdayId = Number(document.getElementById('editScheduleGroupWeekdayId').value);
    const statusId = Number(document.getElementById('editScheduleGroupStatus').value);
    const basePayload = {
      id_class: classId,
      id_weekday: weekdayId,
      id_status: statusId
    };

    const morningPayloads = buildSegmentPayloads('mañana', '[data-edit-schedule-morning-coach-check]', '[data-edit-schedule-morning-time-check]', basePayload);
    const noonPayloads = buildSegmentPayloads('mediodía', '[data-edit-schedule-noon-coach-check]', '[data-edit-schedule-noon-time-check]', basePayload);
    const eveningPayloads = buildSegmentPayloads('tarde/noche', '[data-edit-schedule-evening-coach-check]', '[data-edit-schedule-evening-time-check]', basePayload);

    const payloads = [...morningPayloads, ...noonPayloads, ...eveningPayloads];
    if (!payloads.length) {
      throw new Error('Selecciona al menos un coach y un horario en alguno de los segmentos');
    }
    return payloads;
  };

  const openEditScheduleGroupPanel = (classId, weekdayId, statusId) => {
    const groupItems = state.schedules.filter(
      (entry) => Number(entry.id_class) === Number(classId) && Number(entry.id_weekday) === Number(weekdayId)
    );
    if (!groupItems.length) {
      throw new Error('No se encontraron horarios para el grupo seleccionado');
    }

    document.getElementById('editScheduleGroupSection').classList.remove('hidden');
    document.getElementById('editScheduleGroupClassId').value = String(classId);
    document.getElementById('editScheduleGroupWeekdayId').value = String(weekdayId);
    document.getElementById('editScheduleGroupClassName').value = className(Number(classId));
    document.getElementById('editScheduleGroupWeekdayName').value = weekdayName(Number(weekdayId));
    document.getElementById('editScheduleGroupStatus').value = String(statusId || groupItems[0].id_status || '');

    const selectedCoachBySegment = { morning: new Set(), noon: new Set(), evening: new Set() };
    const selectedSlotBySegment = { morning: new Set(), noon: new Set(), evening: new Set() };

    groupItems.forEach((entry) => {
      const start = normalizeTime(entry.start_time);
      const end = normalizeTime(entry.end_time);
      const hour = Number(start.split(':')[0]);
      const segment = hour < 12 ? 'morning' : (hour < 14 ? 'noon' : 'evening');
      selectedCoachBySegment[segment].add(String(entry.id_coach));
      selectedSlotBySegment[segment].add(`${start}|${end}`);
    });

    document.querySelectorAll('[data-edit-schedule-morning-coach-check]').forEach((input) => {
      input.checked = selectedCoachBySegment.morning.has(String(input.value));
    });
    document.querySelectorAll('[data-edit-schedule-noon-coach-check]').forEach((input) => {
      input.checked = selectedCoachBySegment.noon.has(String(input.value));
    });
    document.querySelectorAll('[data-edit-schedule-evening-coach-check]').forEach((input) => {
      input.checked = selectedCoachBySegment.evening.has(String(input.value));
    });
    document.querySelectorAll('[data-edit-schedule-morning-time-check]').forEach((input) => {
      input.checked = selectedSlotBySegment.morning.has(String(input.value));
    });
    document.querySelectorAll('[data-edit-schedule-noon-time-check]').forEach((input) => {
      input.checked = selectedSlotBySegment.noon.has(String(input.value));
    });
    document.querySelectorAll('[data-edit-schedule-evening-time-check]').forEach((input) => {
      input.checked = selectedSlotBySegment.evening.has(String(input.value));
    });

    updateEditGroupBatchPreview();
  };

  const closeEditScheduleGroupPanel = () => {
    document.getElementById('editScheduleGroupForm').reset();
    document.getElementById('editScheduleGroupSection').classList.add('hidden');
    updateEditGroupBatchPreview();
  };

  document.getElementById('createClassForm').addEventListener('submit', async (event) => { event.preventDefault(); const form = event.currentTarget; try { await request('/classes', { method: 'POST', body: JSON.stringify(classPayload()) }); form.reset(); await refresh(); showMessage('Clase registrada correctamente.', 'success'); } catch (error) { showMessage(error.message, 'error'); } });
  document.getElementById('createScheduleForm').addEventListener('submit', async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    try {
      const payloads = createScheduleBatchPayloads();
      const outcomes = await Promise.allSettled(
        payloads.map((payload) => request('/schedules', { method: 'POST', body: JSON.stringify(payload) }))
      );

      const successCount = outcomes.filter((item) => item.status === 'fulfilled').length;
      const errorMessages = outcomes
        .filter((item) => item.status === 'rejected')
        .map((item) => item.reason?.message || 'Error al crear horario');

      form.reset();
      await refresh();

      if (!successCount) {
        throw new Error(errorMessages[0] || 'No se pudo crear ningun horario');
      }

      if (errorMessages.length) {
        showMessage(`Se crearon ${successCount} horario(s). Algunos fallaron: ${errorMessages[0]}`, 'error');
      } else {
        showMessage(`Se crearon ${successCount} horario(s) correctamente.`, 'success');
      }
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });
  classesTable.addEventListener('click', async (event) => {
    const editId = Number(event.target.getAttribute('data-class-edit')); const deleteId = Number(event.target.getAttribute('data-class-delete'));
    if (editId) { const item = state.classes.find((entry) => entry.id_class === editId); document.getElementById('editClassSection').classList.remove('hidden'); document.getElementById('editClassId').value = editId; document.getElementById('editClassName').value = item.name; document.getElementById('editClassCapacity').value = item.capacity; }
    if (deleteId && window.confirm('¿Eliminar esta clase? También deben eliminarse sus horarios.')) { try { await request(`/classes/${deleteId}`, { method: 'DELETE' }); await refresh(); showMessage('Clase eliminada.', 'success'); } catch (error) { showMessage(error.message, 'error'); } }
  });
  document.getElementById('editClassForm').addEventListener('submit', async (event) => { event.preventDefault(); try { const id = document.getElementById('editClassId').value; await request(`/classes/${id}`, { method: 'PUT', body: JSON.stringify(classPayload(true)) }); document.getElementById('editClassSection').classList.add('hidden'); await refresh(); showMessage('Clase actualizada.', 'success'); } catch (error) { showMessage(error.message, 'error'); } });
  document.querySelector('#schedulesTable').addEventListener('click', async (event) => {
    const groupEditRaw = event.target.getAttribute('data-schedule-group-edit');
    const groupDeleteRaw = event.target.getAttribute('data-schedule-group-delete');
    if (groupEditRaw) {
      try {
        const [groupClassId, groupWeekdayId, groupStatusId] = String(groupEditRaw).split('|');
        openEditScheduleGroupPanel(Number(groupClassId), Number(groupWeekdayId), Number(groupStatusId));
      } catch (error) {
        showMessage(error.message, 'error');
      }
      return;
    }
    if (groupDeleteRaw) {
      try {
        const [groupClassId, groupWeekdayId] = String(groupDeleteRaw).split('|').map((value) => Number(value));
        const existingGroup = state.schedules.filter(
          (entry) => Number(entry.id_class) === groupClassId && Number(entry.id_weekday) === groupWeekdayId
        );
        if (!existingGroup.length) {
          throw new Error('No hay horarios para eliminar en este grupo');
        }
        if (!window.confirm('¿Eliminar todo el grupo de horarios de esta clase en este día?')) {
          return;
        }
        await Promise.all(existingGroup.map((entry) => request(`/schedules/${entry.id_schedule}`, { method: 'DELETE' })));
        await refresh();
        showMessage(`Grupo eliminado: ${existingGroup.length} horario(s).`, 'success');
      } catch (error) {
        showMessage(error.message, 'error');
      }
    }
  });
  document.getElementById('editScheduleGroupForm').addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      const classId = Number(document.getElementById('editScheduleGroupClassId').value);
      const weekdayId = Number(document.getElementById('editScheduleGroupWeekdayId').value);
      const existingGroup = state.schedules.filter(
        (entry) => Number(entry.id_class) === classId && Number(entry.id_weekday) === weekdayId
      );
      if (!existingGroup.length) {
        throw new Error('No hay horarios existentes para actualizar en este grupo');
      }

      if (!window.confirm('Se reemplazarán todos los horarios actuales de esta clase en este día. ¿Deseas continuar?')) {
        return;
      }

      const payloads = createEditGroupBatchPayloads();
      await Promise.all(existingGroup.map((entry) => request(`/schedules/${entry.id_schedule}`, { method: 'DELETE' })));

      const outcomes = await Promise.allSettled(
        payloads.map((payload) => request('/schedules', { method: 'POST', body: JSON.stringify(payload) }))
      );

      const successCount = outcomes.filter((item) => item.status === 'fulfilled').length;
      const errorMessages = outcomes
        .filter((item) => item.status === 'rejected')
        .map((item) => item.reason?.message || 'Error al crear horario');

      await refresh();

      if (!successCount) {
        throw new Error(errorMessages[0] || 'No se pudo actualizar el grupo de horarios');
      }

      closeEditScheduleGroupPanel();
      if (errorMessages.length) {
        showMessage(`Grupo actualizado parcialmente: ${successCount} horario(s) creados. Primer error: ${errorMessages[0]}`, 'error');
      } else {
        showMessage(`Grupo actualizado: ${successCount} horario(s) creados.`, 'success');
      }
    } catch (error) {
      showMessage(error.message, 'error');
    }
  });
  document.getElementById('cancelEditClass').addEventListener('click', () => document.getElementById('editClassSection').classList.add('hidden'));
  document.getElementById('cancelEditScheduleGroup').addEventListener('click', () => closeEditScheduleGroupPanel());
  document.getElementById('classesSearch').addEventListener('input', renderClasses);
  document.getElementById('createScheduleForm').addEventListener('change', (event) => {
    if (!event.target || event.target.type !== 'checkbox') return;
    updateScheduleBatchPreview();
  });
  document.getElementById('editScheduleGroupForm').addEventListener('change', (event) => {
    if (!event.target || event.target.type !== 'checkbox') return;
    updateEditGroupBatchPreview();
  });
  refresh().then(() => showMessage('Datos cargados correctamente.', 'success')).catch((error) => showMessage(error.message, 'error'));
});