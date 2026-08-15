document.addEventListener('DOMContentLoaded', () => {
  const reservationsTable = document.getElementById('reservationsTable');
  if (!reservationsTable) return;

  const state = { token: localStorage.getItem('token') || '', athletes: [], classes: [], schedules: [], statuses: [], weekdays: [], reservations: [], attendance: [] };
  const feedbackEl = document.getElementById('bookingFeedback');
  const authInfoEl = document.getElementById('bookingAuthInfo');

  const showMessage = (text, type = '') => { feedbackEl.className = `message ${type}`.trim(); feedbackEl.textContent = text; };
  const reservationErrorMessage = (error) => {
    const raw = (error?.message || '').toLowerCase();
    if (!raw) return 'No se pudo completar la reservación.';
    if (raw.includes('no hay cupos disponibles')) {
      return 'No hay cupos disponibles para este horario.';
    }
    if (raw.includes('ya tiene una reservacion en ese mismo horario') || raw.includes('ya tienes una reservacion activa para ese horario')) {
      return 'El atleta ya tiene una reserva en ese horario para ese día. Solo se permite una reserva por franja horaria diaria.';
    }
    if (raw.includes('ya tiene una reservacion para esa clase en ese día') || raw.includes('ya tienes una reservacion activa para esa clase y fecha')) {
      return 'El atleta ya tiene una reserva en esa clase para ese día. No se permite reservar la misma clase más de una vez.';
    }
    if (raw.includes('horario seleccionado no pertenece a la clase')) {
      return 'El horario elegido no corresponde a la clase seleccionada.';
    }
    return error.message;
  };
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
  const athleteName = (id) => { const athlete = state.athletes.find((item) => item.id_athlete === id); return athlete ? `${athlete.first_name} ${athlete.last_name}` : 'Atleta no disponible'; };
  const className = (id) => state.classes.find((item) => item.id_class === id)?.name || 'Clase no disponible';
  const reservationStatuses = () => state.statuses.filter((item) => ['reservada', 'reserved', 'cancelada', 'cancelled', 'canceled'].includes(item.name.toLowerCase()));
  const statusName = (id) => { const status = state.statuses.find((item) => item.id_status_reservation === id); return ['cancelada', 'cancelled', 'canceled'].includes(status?.name.toLowerCase()) ? 'Cancelada' : status ? 'Reservada' : 'Sin estatus'; };
  const weekdayName = (id) => state.weekdays.find((item) => item.id_weekday === id)?.name || '';
  const time = (value) => (value || '').slice(0, 5);
  const scheduleLabel = (schedule) => `${weekdayName(schedule.id_weekday)} ${time(schedule.start_time)} - ${time(schedule.end_time)}`;
  const reservationLabel = (reservation) => { const schedule = state.schedules.find((item) => item.id_schedule === reservation.id_schedule); return `#${reservation.id_reservation} · ${athleteName(reservation.id_athlete)} · ${className(reservation.id_class)} · ${schedule ? scheduleLabel(schedule) : 'Horario no disponible'} · ${reservation.reservation_date}`; };
  const formatDateTime = (value) => value ? new Date(value).toLocaleString('es-VE', { dateStyle: 'short', timeStyle: 'short' }) : '';

  const fillSchedules = (selectId, classId) => {
    const items = state.schedules.filter((item) => item.id_class === Number(classId));
    fillSelect([selectId], items, 'id_schedule', scheduleLabel);
  };
  const refresh = async () => {
    const [me, athletes, classes, schedules, statuses, weekdays, reservations, attendance] = await Promise.all([request('/auth/me'), request('/athletes'), request('/classes'), request('/schedules'), request('/status-reservations'), request('/weekdays'), request('/reservations'), request('/attendance')]);
    Object.assign(state, { athletes: athletes || [], classes: classes || [], schedules: schedules || [], statuses: statuses || [], weekdays: weekdays || [], reservations: reservations || [], attendance: attendance || [] });
    authInfoEl.textContent = `Conectado como ${me.user?.username || 'usuario'} · Box: ${me.user?.box_name || 'sin asignar'}`;
    fillSelect(['reservationAthlete', 'editReservationAthlete'], state.athletes, 'id_athlete', (item) => `${item.first_name} ${item.last_name}`);
    fillSelect(['reservationClass', 'editReservationClass'], state.classes, 'id_class', (item) => item.name);
    fillSelect(['reservationStatus', 'editReservationStatus'], reservationStatuses(), 'id_status_reservation', statusNameForOption);
    fillSelect(['attendanceReservation'], state.reservations.filter((item) => item.id_schedule && statusName(item.id_status) === 'Reservada'), 'id_reservation', reservationLabel);
    fillSchedules('reservationSchedule', document.getElementById('reservationClass').value);
    fillSchedules('editReservationSchedule', document.getElementById('editReservationClass').value);
    renderReservations();
    renderAttendance();
  };
  const statusNameForOption = (item) => ['cancelada', 'cancelled', 'canceled'].includes(item.name.toLowerCase()) ? 'Cancelada' : 'Reservada';
  const renderReservations = () => {
    const tbody = reservationsTable.querySelector('tbody');
    tbody.innerHTML = '';
    const query = document.getElementById('reservationsSearch').value.trim().toLowerCase();
    state.reservations.forEach((item) => {
      const schedule = state.schedules.find((entry) => entry.id_schedule === item.id_schedule);
      const searchable = [item.id_reservation, athleteName(item.id_athlete), className(item.id_class), schedule ? scheduleLabel(schedule) : '', item.reservation_date, statusName(item.id_status)].join(' ').toLowerCase();
      if (query && !searchable.includes(query)) return;
      const row = document.createElement('tr');
      row.innerHTML = `<td>${item.id_reservation}</td><td>${athleteName(item.id_athlete)}</td><td>${className(item.id_class)}</td><td>${schedule ? scheduleLabel(schedule) : 'Horario no disponible'}</td><td>${item.reservation_date}</td><td>${statusName(item.id_status)}</td><td><button type="button" class="table-btn" data-reservation-edit="${item.id_reservation}">Editar</button><button type="button" class="table-btn" data-reservation-cancel="${item.id_reservation}">Cancelar</button><button type="button" class="table-btn danger" data-reservation-delete="${item.id_reservation}">Eliminar</button></td>`;
      tbody.appendChild(row);
    });
  };
  const renderAttendance = () => {
    const tbody = document.querySelector('#attendanceTable tbody');
    tbody.innerHTML = '';
    const query = document.getElementById('attendanceSearch').value.trim().toLowerCase();
    state.attendance.forEach((item) => {
      const schedule = state.schedules.find((entry) => entry.id_schedule === item.id_schedule);
      const reservation = state.reservations.find((entry) => entry.id_reservation === item.id_reservation);
      const attendanceStatus = item.attended ? 'Presente' : 'Ausente';
      const searchable = [item.id_attendance, item.id_reservation, athleteName(item.id_athlete), className(item.id_class), schedule ? scheduleLabel(schedule) : '', attendanceStatus, formatDateTime(item.registration_time)].join(' ').toLowerCase();
      if (query && !searchable.includes(query)) return;
      const row = document.createElement('tr');
      row.innerHTML = `<td>${item.id_attendance}</td><td>${reservation ? `#${reservation.id_reservation}` : 'Sin reserva'}</td><td>${athleteName(item.id_athlete)}</td><td>${className(item.id_class)}</td><td>${schedule ? scheduleLabel(schedule) : 'Horario no disponible'}</td><td>${attendanceStatus}</td><td>${formatDateTime(item.registration_time)}</td><td><button type="button" class="table-btn" data-attendance-edit="${item.id_attendance}">Editar</button><button type="button" class="table-btn danger" data-attendance-delete="${item.id_attendance}">Eliminar</button></td>`;
      tbody.appendChild(row);
    });
  };
  const reservationPayload = (editing = false) => {
    const prefix = editing ? 'editReservation' : 'reservation';
    return { id_athlete: Number(document.getElementById(`${prefix}Athlete`).value), id_class: Number(document.getElementById(`${prefix}Class`).value), id_schedule: Number(document.getElementById(`${prefix}Schedule`).value), id_status: Number(document.getElementById(`${prefix}Status`).value), reservation_date: document.getElementById(`${prefix}Date`).value };
  };
  const attendancePayload = (editing = false) => {
    const prefix = editing ? 'editAttendance' : 'attendance';
    const payload = { attended: document.getElementById(`${prefix}Present`).value === 'true', absence_note: document.getElementById(`${prefix}AbsenceNote`).value.trim() || null };
    if (!editing) payload.id_reservation = Number(document.getElementById('attendanceReservation').value);
    return payload;
  };

  document.getElementById('reservationClass').addEventListener('change', (event) => fillSchedules('reservationSchedule', event.target.value));
  document.getElementById('editReservationClass').addEventListener('change', (event) => fillSchedules('editReservationSchedule', event.target.value));
  document.getElementById('createReservationForm').addEventListener('submit', async (event) => { event.preventDefault(); const form = event.currentTarget; try { await request('/reservations', { method: 'POST', body: JSON.stringify(reservationPayload()) }); form.reset(); await refresh(); showMessage('Reserva registrada correctamente.', 'success'); } catch (error) { showMessage(reservationErrorMessage(error), 'error'); } });
  document.getElementById('createAttendanceForm').addEventListener('submit', async (event) => { event.preventDefault(); const form = event.currentTarget; try { await request('/attendance', { method: 'POST', body: JSON.stringify(attendancePayload()) }); form.reset(); await refresh(); showMessage('Asistencia registrada correctamente.', 'success'); } catch (error) { showMessage(error.message, 'error'); } });
  reservationsTable.addEventListener('click', async (event) => {
    const editId = Number(event.target.getAttribute('data-reservation-edit')); const cancelId = Number(event.target.getAttribute('data-reservation-cancel')); const deleteId = Number(event.target.getAttribute('data-reservation-delete'));
    if (editId) { const item = state.reservations.find((entry) => entry.id_reservation === editId); document.getElementById('editReservationSection').classList.remove('hidden'); document.getElementById('editReservationId').value = editId; document.getElementById('editReservationAthlete').value = item.id_athlete; document.getElementById('editReservationClass').value = item.id_class; fillSchedules('editReservationSchedule', item.id_class); document.getElementById('editReservationSchedule').value = item.id_schedule; document.getElementById('editReservationStatus').value = item.id_status; document.getElementById('editReservationDate').value = item.reservation_date; }
    if (cancelId && window.confirm('¿Cancelar esta reserva?')) { try { await request(`/reservations/${cancelId}/cancel`, { method: 'PATCH' }); await refresh(); showMessage('Reserva cancelada.', 'success'); } catch (error) { showMessage(reservationErrorMessage(error), 'error'); } }
    if (deleteId && window.confirm('¿Eliminar esta reserva?')) { try { await request(`/reservations/${deleteId}`, { method: 'DELETE' }); await refresh(); showMessage('Reserva eliminada.', 'success'); } catch (error) { showMessage(error.message, 'error'); } }
  });
  document.getElementById('editReservationForm').addEventListener('submit', async (event) => { event.preventDefault(); try { const id = document.getElementById('editReservationId').value; await request(`/reservations/${id}`, { method: 'PUT', body: JSON.stringify(reservationPayload(true)) }); document.getElementById('editReservationSection').classList.add('hidden'); await refresh(); showMessage('Reserva actualizada.', 'success'); } catch (error) { showMessage(reservationErrorMessage(error), 'error'); } });
  document.querySelector('#attendanceTable').addEventListener('click', async (event) => {
    const editId = Number(event.target.getAttribute('data-attendance-edit')); const deleteId = Number(event.target.getAttribute('data-attendance-delete'));
    if (editId) { const item = state.attendance.find((entry) => entry.id_attendance === editId); const reservation = state.reservations.find((entry) => entry.id_reservation === item.id_reservation); document.getElementById('editAttendanceSection').classList.remove('hidden'); document.getElementById('editAttendanceId').value = editId; document.getElementById('editAttendanceReservationInfo').textContent = reservation ? `Reserva: ${reservationLabel(reservation)}` : 'Registro histórico sin reserva asociada.'; document.getElementById('editAttendancePresent').value = String(item.attended); document.getElementById('editAttendanceAbsenceNote').value = item.absence_note || ''; }
    if (deleteId && window.confirm('¿Eliminar este registro de asistencia?')) { try { await request(`/attendance/${deleteId}`, { method: 'DELETE' }); await refresh(); showMessage('Asistencia eliminada.', 'success'); } catch (error) { showMessage(error.message, 'error'); } }
  });
  document.getElementById('editAttendanceForm').addEventListener('submit', async (event) => { event.preventDefault(); try { const id = document.getElementById('editAttendanceId').value; await request(`/attendance/${id}`, { method: 'PUT', body: JSON.stringify(attendancePayload(true)) }); document.getElementById('editAttendanceSection').classList.add('hidden'); await refresh(); showMessage('Asistencia actualizada.', 'success'); } catch (error) { showMessage(error.message, 'error'); } });
  document.getElementById('cancelEditReservation').addEventListener('click', () => document.getElementById('editReservationSection').classList.add('hidden'));
  document.getElementById('cancelEditAttendance').addEventListener('click', () => document.getElementById('editAttendanceSection').classList.add('hidden'));
  document.getElementById('reservationsSearch').addEventListener('input', renderReservations);
  document.getElementById('attendanceSearch').addEventListener('input', renderAttendance);
  refresh().then(() => showMessage('Datos cargados correctamente.', 'success')).catch((error) => showMessage(error.message, 'error'));
});