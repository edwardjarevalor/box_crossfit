document.addEventListener('DOMContentLoaded', () => {
  const classesTable = document.getElementById('classesTable');
  if (!classesTable) return;

  const state = { token: localStorage.getItem('token') || '', coaches: [], classes: [], schedules: [], weekdays: [], statuses: [] };
  const feedbackEl = document.getElementById('classesFeedback');
  const authInfoEl = document.getElementById('classesAuthInfo');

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
    select.innerHTML = '<option value="" disabled selected>Seleccione una opción</option>';
    items.forEach((item) => { const option = document.createElement('option'); option.value = item[idKey]; option.textContent = label(item); select.appendChild(option); });
  });
  const className = (id) => state.classes.find((item) => item.id_class === id)?.name || 'Clase no disponible';
  const coachName = (id) => { const coach = state.coaches.find((item) => item.id_coach === id); return coach ? `${coach.first_name} ${coach.last_name}` : 'Coach no disponible'; };
  const weekdayName = (id) => state.weekdays.find((item) => item.id_weekday === id)?.name || '';
  const statusName = (id) => state.statuses.find((item) => item.id_status_class === id)?.description || '';
  const normalizeTime = (value) => (value || '').slice(0, 5);

  const refresh = async () => {
    const [me, coaches, classes, schedules, weekdays, statuses] = await Promise.all([request('/auth/me'), request('/coaches'), request('/classes'), request('/schedules'), request('/weekdays'), request('/status-classes')]);
    state.coaches = coaches || []; state.classes = classes || []; state.schedules = schedules || []; state.weekdays = weekdays || []; state.statuses = statuses || [];
    authInfoEl.textContent = `Conectado como ${me.user?.username || 'usuario'} · Box: ${me.user?.box_name || 'sin asignar'}`;
    fillSelect(['scheduleClass', 'editScheduleClass'], state.classes, 'id_class', (item) => item.name);
    fillSelect(['scheduleCoach', 'editScheduleCoach'], state.coaches, 'id_coach', (coach) => `${coach.first_name} ${coach.last_name}`);
    fillSelect(['scheduleWeekday', 'editScheduleWeekday'], state.weekdays, 'id_weekday', (item) => item.name);
    fillSelect(['scheduleStatus', 'editScheduleStatus'], state.statuses, 'id_status_class', (item) => item.description);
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
    const tbody = document.querySelector('#schedulesTable tbody'); tbody.innerHTML = '';
    state.schedules.forEach((item) => { const row = document.createElement('tr'); row.innerHTML = `<td>${item.id_schedule}</td><td>${className(item.id_class)}</td><td>${coachName(item.id_coach)}</td><td>${weekdayName(item.id_weekday)}</td><td>${normalizeTime(item.start_time)} - ${normalizeTime(item.end_time)}</td><td>${statusName(item.id_status)}</td><td><button type="button" class="table-btn" data-schedule-edit="${item.id_schedule}">Editar</button><button type="button" class="table-btn danger" data-schedule-delete="${item.id_schedule}">Eliminar</button></td>`; tbody.appendChild(row); });
  };
  const classPayload = (editing = false) => {
    const prefix = editing ? 'editClass' : 'class';
    return { name: document.getElementById(`${prefix}Name`).value.trim(), capacity: Number(document.getElementById(`${prefix}Capacity`).value) };
  };
  const schedulePayload = (editing = false) => {
    const prefix = editing ? 'editSchedule' : 'schedule';
    return { id_class: Number(document.getElementById(`${prefix}Class`).value), id_coach: Number(document.getElementById(`${prefix}Coach`).value), id_weekday: Number(document.getElementById(`${prefix}Weekday`).value), id_status: Number(document.getElementById(`${prefix}Status`).value), start_time: document.getElementById(`${prefix}StartTime`).value, end_time: document.getElementById(`${prefix}EndTime`).value };
  };

  document.getElementById('createClassForm').addEventListener('submit', async (event) => { event.preventDefault(); const form = event.currentTarget; try { await request('/classes', { method: 'POST', body: JSON.stringify(classPayload()) }); form.reset(); await refresh(); showMessage('Clase registrada correctamente.', 'success'); } catch (error) { showMessage(error.message, 'error'); } });
  document.getElementById('createScheduleForm').addEventListener('submit', async (event) => { event.preventDefault(); const form = event.currentTarget; try { await request('/schedules', { method: 'POST', body: JSON.stringify(schedulePayload()) }); form.reset(); await refresh(); showMessage('Horario asignado correctamente.', 'success'); } catch (error) { showMessage(error.message, 'error'); } });
  classesTable.addEventListener('click', async (event) => {
    const editId = Number(event.target.getAttribute('data-class-edit')); const deleteId = Number(event.target.getAttribute('data-class-delete'));
    if (editId) { const item = state.classes.find((entry) => entry.id_class === editId); document.getElementById('editClassSection').classList.remove('hidden'); document.getElementById('editClassId').value = editId; document.getElementById('editClassName').value = item.name; document.getElementById('editClassCapacity').value = item.capacity; }
    if (deleteId && window.confirm('¿Eliminar esta clase? También deben eliminarse sus horarios.')) { try { await request(`/classes/${deleteId}`, { method: 'DELETE' }); await refresh(); showMessage('Clase eliminada.', 'success'); } catch (error) { showMessage(error.message, 'error'); } }
  });
  document.getElementById('editClassForm').addEventListener('submit', async (event) => { event.preventDefault(); try { const id = document.getElementById('editClassId').value; await request(`/classes/${id}`, { method: 'PUT', body: JSON.stringify(classPayload(true)) }); document.getElementById('editClassSection').classList.add('hidden'); await refresh(); showMessage('Clase actualizada.', 'success'); } catch (error) { showMessage(error.message, 'error'); } });
  document.querySelector('#schedulesTable').addEventListener('click', async (event) => {
    const editId = Number(event.target.getAttribute('data-schedule-edit')); const deleteId = Number(event.target.getAttribute('data-schedule-delete'));
    if (editId) { const item = state.schedules.find((entry) => entry.id_schedule === editId); document.getElementById('editScheduleSection').classList.remove('hidden'); document.getElementById('editScheduleId').value = editId; document.getElementById('editScheduleClass').value = item.id_class; document.getElementById('editScheduleCoach').value = item.id_coach; document.getElementById('editScheduleWeekday').value = item.id_weekday; document.getElementById('editScheduleStatus').value = item.id_status; document.getElementById('editScheduleStartTime').value = normalizeTime(item.start_time); document.getElementById('editScheduleEndTime').value = normalizeTime(item.end_time); }
    if (deleteId && window.confirm('¿Eliminar este horario?')) { try { await request(`/schedules/${deleteId}`, { method: 'DELETE' }); await refresh(); showMessage('Horario eliminado.', 'success'); } catch (error) { showMessage(error.message, 'error'); } }
  });
  document.getElementById('editScheduleForm').addEventListener('submit', async (event) => { event.preventDefault(); try { const id = document.getElementById('editScheduleId').value; await request(`/schedules/${id}`, { method: 'PUT', body: JSON.stringify(schedulePayload(true)) }); document.getElementById('editScheduleSection').classList.add('hidden'); await refresh(); showMessage('Horario actualizado.', 'success'); } catch (error) { showMessage(error.message, 'error'); } });
  document.getElementById('cancelEditClass').addEventListener('click', () => document.getElementById('editClassSection').classList.add('hidden'));
  document.getElementById('cancelEditSchedule').addEventListener('click', () => document.getElementById('editScheduleSection').classList.add('hidden'));
  document.getElementById('classesSearch').addEventListener('input', renderClasses);
  refresh().then(() => showMessage('Datos cargados correctamente.', 'success')).catch((error) => showMessage(error.message, 'error'));
});