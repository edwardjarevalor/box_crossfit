document.addEventListener('DOMContentLoaded', () => {
  const table = document.getElementById('membershipsTable');
  if (!table) return;
  const state = { token: localStorage.getItem('token') || '', athletes: [], types: [], statuses: [], memberships: [], editingTypeId: null };
  const feedback = document.getElementById('membershipsFeedback') || document.getElementById('billingFeedback');
  const message = (text, type = '') => { if (!feedback) return; feedback.className = `message ${type}`.trim(); feedback.textContent = text; };
  const request = async (path, options = {}) => { if (!state.token) throw new Error('No hay token. Inicia sesión primero.'); const response = await fetch(`${window.location.origin}${path}`, { ...options, headers: { Authorization: `Bearer ${state.token}`, 'Content-Type': 'application/json' } }); const data = await response.json().catch(() => ({})); if (!response.ok) throw new Error(data.error || `Error ${response.status}`); return data; };
  const fill = (id, items, key, label) => { const select = document.getElementById(id); if (!select) return null; select.innerHTML = '<option value="" disabled selected>Seleccione una opción</option>'; items.forEach((item) => { const option = document.createElement('option'); option.value = item[key]; option.textContent = label(item); select.appendChild(option); }); return select; };
  const athlete = (id) => { const item = state.athletes.find((entry) => entry.id_athlete === id); return item ? `${item.first_name} ${item.last_name}` : 'Atleta no disponible'; };
  const type = (id) => state.types.find((entry) => entry.id_type === id)?.name || 'Tipo no disponible';
  const status = (id) => state.statuses.find((entry) => entry.id_status_membership === id)?.name || 'Sin estatus';
  const memberNames = (item) => (item.member_ids || [item.id_athlete]).map(athlete).join(', ');
  const renderTypesList = () => {
    const list = document.getElementById('membershipTypesList');
    if (!list) return;
    list.innerHTML = '';
    if (!state.types.length) {
      const empty = document.createElement('li');
      empty.textContent = 'No hay tipos de membresía registrados.';
      list.appendChild(empty);
      return;
    }
    state.types.forEach((item) => {
      const row = document.createElement('li');
      const mode = item.plan_kind === 'grupal' ? 'Grupal' : 'Individual';
      row.innerHTML = `${item.name} · ${mode} · cupo ${item.max_members || 1} <button type="button" class="table-btn" data-edit-type="${item.id_type}">Editar</button>`;
      list.appendChild(row);
    });
  };
  const resetTypeForm = () => {
    state.editingTypeId = null;
    document.getElementById('createMembershipTypeForm').reset();
    const maxMembers = document.getElementById('membershipMaxMembers');
    if (maxMembers) maxMembers.value = 1;
    document.getElementById('membershipTypeFormTitle').textContent = 'Nuevo tipo de membresía';
    document.getElementById('membershipTypeSubmit').textContent = 'Registrar tipo';
    document.getElementById('cancelMembershipTypeEdit').classList.add('hidden');
  };
  const syncMemberControl = () => { const typeSelect = document.getElementById('membershipType'); const members = document.getElementById('membershipMembers'); if (!typeSelect || !members) return; const selectedType = state.types.find((item) => item.id_type === Number(typeSelect.value)); const grouped = selectedType?.plan_kind === 'grupal'; members.multiple = grouped; members.size = grouped ? Math.min(selectedType.max_members, 6) : 1; if (!grouped && members.selectedOptions.length > 1) members.value = members.selectedOptions[0].value; };
  const render = () => { const query = document.getElementById('membershipsSearch').value.trim().toLowerCase(); const body = table.querySelector('tbody'); body.innerHTML = ''; state.memberships.filter((item) => !query || `${item.id_membership} ${memberNames(item)} ${type(item.id_type)} ${status(item.id_status)} ${item.start_date} ${item.end_date}`.toLowerCase().includes(query)).forEach((item) => { const row = document.createElement('tr'); row.innerHTML = `<td>${item.id_membership}</td><td>${memberNames(item)}</td><td>${type(item.id_type)}</td><td>${status(item.id_status)}</td><td>${item.start_date} - ${item.end_date}</td><td><button type="button" class="table-btn danger" data-delete="${item.id_membership}">Eliminar</button></td>`; body.appendChild(row); }); };
  const refresh = async () => { const [me, athletes, types, statuses, memberships] = await Promise.all([request('/auth/me'), request('/athletes'), request('/type-memberships'), request('/status-memberships'), request('/memberships')]); Object.assign(state, { athletes: athletes || [], types: types || [], statuses: statuses || [], memberships: memberships || [] }); const authInfo = document.getElementById('membershipsAuthInfo') || document.getElementById('billingAuthInfo'); if (authInfo) authInfo.textContent = `Conectado como ${me.user?.username || 'usuario'} · Box: ${me.user?.box_name || 'sin asignar'}`; fill('membershipAthlete', state.athletes, 'id_athlete', (item) => `${item.first_name} ${item.last_name}`); fill('membershipMembers', state.athletes, 'id_athlete', (item) => `${item.first_name} ${item.last_name}`); fill('membershipType', state.types, 'id_type', (item) => item.name); fill('membershipStatus', state.statuses, 'id_status_membership', (item) => item.name); renderTypesList(); syncMemberControl(); render(); };
  document.getElementById('membershipType').addEventListener('change', syncMemberControl);
  document.getElementById('createMembershipForm').addEventListener('submit', async (event) => { event.preventDefault(); const form = event.currentTarget; try { const holderId = Number(document.getElementById('membershipAthlete').value); const membersSelect = document.getElementById('membershipMembers'); const memberIds = membersSelect ? Array.from(membersSelect.selectedOptions).map((option) => Number(option.value)) : [holderId]; if (!memberIds.includes(holderId)) memberIds.unshift(holderId); await request('/memberships', { method: 'POST', body: JSON.stringify({ id_athlete: holderId, member_ids: memberIds, id_type: Number(document.getElementById('membershipType').value), id_status: Number(document.getElementById('membershipStatus').value), start_date: document.getElementById('membershipStart').value, end_date: document.getElementById('membershipEnd').value }) }); form.reset(); await refresh(); message('Membresía registrada.', 'success'); } catch (error) { message(error.message, 'error'); } });
  document.getElementById('createMembershipTypeForm').addEventListener('submit', async (event) => { event.preventDefault(); try { const planKind = document.getElementById('membershipPlanKind'); const maxMembers = document.getElementById('membershipMaxMembers'); const payload = { name: document.getElementById('membershipTypeName').value.trim(), description: document.getElementById('membershipTypeDescription').value.trim() || null, plan_kind: planKind?.value || 'individual', max_members: Number(maxMembers?.value || 1) }; const id = state.editingTypeId; await request(id ? `/type-memberships/${id}` : '/type-memberships', { method: id ? 'PUT' : 'POST', body: JSON.stringify(payload) }); resetTypeForm(); await refresh(); message(id ? 'Tipo actualizado.' : 'Tipo registrado.', 'success'); } catch (error) { message(error.message, 'error'); } });
  document.getElementById('cancelMembershipTypeEdit').addEventListener('click', resetTypeForm);
  document.getElementById('membershipTypesList').addEventListener('click', (event) => { const id = Number(event.target.getAttribute('data-edit-type')); if (!id) return; const typeRow = state.types.find((item) => item.id_type === id); if (!typeRow) return; document.getElementById('membershipTypeName').value = typeRow.name || ''; document.getElementById('membershipTypeDescription').value = typeRow.description || ''; document.getElementById('membershipPlanKind').value = typeRow.plan_kind || 'individual'; document.getElementById('membershipMaxMembers').value = typeRow.max_members || 1; state.editingTypeId = id; document.getElementById('membershipTypeFormTitle').textContent = `Editar tipo: ${typeRow.name}`; document.getElementById('membershipTypeSubmit').textContent = 'Guardar cambios'; document.getElementById('cancelMembershipTypeEdit').classList.remove('hidden'); });
  table.addEventListener('click', async (event) => { const id = Number(event.target.getAttribute('data-delete')); if (id && window.confirm('¿Eliminar esta membresía?')) { try { await request(`/memberships/${id}`, { method: 'DELETE' }); await refresh(); message('Membresía eliminada.', 'success'); } catch (error) { message(error.message, 'error'); } } });
  document.getElementById('membershipsSearch').addEventListener('input', render);
  refresh().then(() => message('Datos cargados correctamente.', 'success')).catch((error) => message(error.message, 'error'));
});