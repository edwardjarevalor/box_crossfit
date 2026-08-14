document.addEventListener('DOMContentLoaded', () => {
  const membershipsTable = document.getElementById('membershipsTable');
  if (!membershipsTable) return;
  const membershipTypesTable = document.getElementById('membershipTypesTable');

  const state = { token: localStorage.getItem('token') || '', athletes: [], membershipTypes: [], membershipStatuses: [], memberships: [], editingMembershipId: null, editingTypeId: null };
  const feedbackEl = document.getElementById('billingFeedback') || document.getElementById('membershipsFeedback');
  const authInfoEl = document.getElementById('billingAuthInfo') || document.getElementById('membershipsAuthInfo');
  const showMessage = (text, type = '') => { if (!feedbackEl) return; feedbackEl.className = `message ${type}`.trim(); feedbackEl.textContent = text; };
  const request = async (path, options = {}) => { if (!state.token) throw new Error('No hay token. Inicia sesión primero.'); const response = await fetch(`${window.location.origin}${path}`, { ...options, headers: { Authorization: `Bearer ${state.token}`, 'Content-Type': 'application/json', ...(options.headers || {}) } }); const payload = await response.json().catch(() => ({})); if (!response.ok) throw new Error(payload.error || `Error ${response.status}`); return payload; };
  const fillSelect = (id, items, idKey, label) => { const select = document.getElementById(id); if (!select) return null; select.innerHTML = '<option value="" disabled selected>Seleccione una opción</option>'; items.forEach((item) => { const option = document.createElement('option'); option.value = item[idKey]; option.textContent = label(item); select.appendChild(option); }); return select; };
  const athleteName = (id) => { const athlete = state.athletes.find((item) => item.id_athlete === id); return athlete ? `${athlete.first_name} ${athlete.last_name}` : 'Atleta no disponible'; };
  const typeName = (id) => state.membershipTypes.find((item) => item.id_type === id)?.name || 'Tipo no disponible';
  const membershipStatus = (id) => state.membershipStatuses.find((item) => item.id_status_membership === id)?.name || 'Sin estatus';
  const memberNames = (item) => (item.member_ids || [item.id_athlete]).map(athleteName).join(', ');
  const filterItems = (items, searchId, value) => { const query = document.getElementById(searchId).value.trim().toLowerCase(); return query ? items.filter((item) => value(item).toLowerCase().includes(query)) : items; };

  const refresh = async () => {
    const [me, athletes, membershipTypes, membershipStatuses, memberships] = await Promise.all([request('/auth/me'), request('/athletes'), request('/type-memberships'), request('/status-memberships'), request('/memberships')]);
    Object.assign(state, { athletes: athletes || [], membershipTypes: membershipTypes || [], membershipStatuses: membershipStatuses || [], memberships: memberships || [] });
    if (authInfoEl) authInfoEl.textContent = `Conectado como ${me.user?.username || 'usuario'} · Box: ${me.user?.box_name || 'sin asignar'}`;
    fillSelect('membershipAthlete', state.athletes, 'id_athlete', (item) => `${item.first_name} ${item.last_name}`);
    fillSelect('membershipType', state.membershipTypes, 'id_type', (item) => `${item.name} · $${Number(item.price || 0).toFixed(2)}`);
    fillSelect('membershipStatus', state.membershipStatuses, 'id_status_membership', (item) => item.name);
    syncMemberControl(); renderMemberships(); renderMembershipTypes();
  };
  const selectedMemberIds = () => Array.from(document.querySelectorAll('#membershipMembers input:checked')).map((input) => Number(input.value));
  const syncMemberControl = (selectedIds = selectedMemberIds()) => {
    const typeSelect = document.getElementById('membershipType');
    const holder = document.getElementById('membershipAthlete');
    const field = document.getElementById('membershipMembersField');
    const members = document.getElementById('membershipMembers');
    const help = document.getElementById('membershipMembersHelp');
    if (!typeSelect || !holder || !field || !members || !help) return;

    const type = state.membershipTypes.find((item) => item.id_type === Number(typeSelect.value));
    const grouped = String(type?.plan_kind || '').trim().toLowerCase() === 'grupal';
    field.classList.toggle('hidden', !grouped);
    members.innerHTML = '';
    if (!grouped) return;

    const maxMembers = Number(type.max_members);
    const holderId = Number(holder.value);
    const selected = new Set(selectedIds);
    if (holderId) selected.add(holderId);
    const cappedSelected = Array.from(selected).slice(0, maxMembers);
    const selectedSet = new Set(cappedSelected);
    help.textContent = `${selectedSet.size} de ${maxMembers} atletas seleccionados. El titular está incluido.`;
    state.athletes.forEach((athlete) => {
      const athleteId = athlete.id_athlete;
      const choice = document.createElement('label');
      choice.className = 'membership-member-choice';
      const input = document.createElement('input');
      input.type = 'checkbox';
      input.value = athleteId;
      input.checked = selectedSet.has(athleteId);
      input.disabled = athleteId === holderId || (!input.checked && selectedSet.size >= maxMembers);
      input.addEventListener('change', () => {
        if (input.checked && selectedMemberIds().length > maxMembers) {
          input.checked = false;
          showMessage(`Esta membresía admite como máximo ${maxMembers} atletas.`, 'error');
        }
        syncMemberControl();
      });
      choice.append(input, document.createTextNode(` ${athlete.first_name} ${athlete.last_name}`));
      members.appendChild(choice);
    });
  };
  const renderMemberships = () => { const body = membershipsTable.querySelector('tbody'); body.innerHTML = ''; filterItems(state.memberships, 'membershipsSearch', (item) => `${item.id_membership} ${memberNames(item)} ${typeName(item.id_type)} ${membershipStatus(item.id_status)} ${item.start_date} ${item.end_date}`).forEach((item) => { const row = document.createElement('tr'); row.innerHTML = `<td>${item.id_membership}</td><td>${memberNames(item)}</td><td>${typeName(item.id_type)}</td><td>${membershipStatus(item.id_status)}</td><td>${item.start_date} - ${item.end_date}</td><td><button class="table-btn" type="button" data-membership-edit="${item.id_membership}">Editar</button><button class="table-btn danger" type="button" data-membership-delete="${item.id_membership}">Eliminar</button></td>`; body.appendChild(row); }); };
  const renderMembershipTypes = () => { if (!membershipTypesTable) return; const body = membershipTypesTable.querySelector('tbody'); body.innerHTML = ''; state.membershipTypes.forEach((item) => { const row = document.createElement('tr'); row.innerHTML = `<td>${item.name}</td><td>$${Number(item.price || 0).toFixed(2)}</td><td>${item.plan_kind === 'grupal' ? 'Grupal' : 'Individual'}</td><td>${item.max_members || 1}</td><td>${item.description || ''}</td><td><button class="table-btn" type="button" data-type-edit="${item.id_type}">Editar</button></td>`; body.appendChild(row); }); };
  const submit = (formId, path, payload) => document.getElementById(formId).addEventListener('submit', async (event) => { event.preventDefault(); const form = event.currentTarget; try { await request(path, { method: 'POST', body: JSON.stringify(payload()) }); form.reset(); await refresh(); showMessage('Registro creado correctamente.', 'success'); } catch (error) { showMessage(error.message, 'error'); } });
  const resetMembershipForm = () => { state.editingMembershipId = null; document.getElementById('createMembershipForm').reset(); document.getElementById('membershipFormTitle').textContent = 'Registrar membresía'; document.getElementById('membershipSubmit').textContent = 'Registrar membresía'; document.getElementById('cancelMembershipEdit').classList.add('hidden'); syncMemberControl(); };
  const membershipPayload = () => { const holderId = Number(document.getElementById('membershipAthlete').value); const type = state.membershipTypes.find((item) => item.id_type === Number(document.getElementById('membershipType').value)); const memberIds = type?.plan_kind === 'grupal' ? selectedMemberIds() : [holderId]; if (!memberIds.includes(holderId)) memberIds.unshift(holderId); return { id_athlete: holderId, member_ids: memberIds, id_type: Number(document.getElementById('membershipType').value), id_status: Number(document.getElementById('membershipStatus').value), start_date: document.getElementById('membershipStart').value, end_date: document.getElementById('membershipEnd').value }; };
  document.getElementById('createMembershipForm').addEventListener('submit', async (event) => { event.preventDefault(); try { const id = state.editingMembershipId; await request(id ? `/memberships/${id}` : '/memberships', { method: id ? 'PUT' : 'POST', body: JSON.stringify(membershipPayload()) }); resetMembershipForm(); await refresh(); showMessage(id ? 'Membresía actualizada.' : 'Membresía registrada.', 'success'); } catch (error) { showMessage(error.message, 'error'); } });
  const resetMembershipTypeForm = () => { state.editingTypeId = null; document.getElementById('createMembershipTypeForm').reset(); document.getElementById('membershipMaxMembers').value = 1; document.getElementById('membershipTypeFormTitle').textContent = 'Nuevo tipo de membresía'; document.getElementById('membershipTypeSubmit').textContent = 'Registrar tipo'; document.getElementById('cancelMembershipTypeEdit').classList.add('hidden'); };
  const membershipTypePayload = () => ({ name: document.getElementById('membershipTypeName').value.trim(), description: document.getElementById('membershipTypeDescription').value.trim() || null, price: Number(document.getElementById('membershipPrice').value), plan_kind: document.getElementById('membershipPlanKind').value, max_members: Number(document.getElementById('membershipMaxMembers').value) });
  document.getElementById('createMembershipTypeForm').addEventListener('submit', async (event) => { event.preventDefault(); try { const id = state.editingTypeId; await request(id ? `/type-memberships/${id}` : '/type-memberships', { method: id ? 'PUT' : 'POST', body: JSON.stringify(membershipTypePayload()) }); resetMembershipTypeForm(); await refresh(); showMessage(id ? 'Tipo de membresía actualizado.' : 'Tipo de membresía registrado.', 'success'); } catch (error) { showMessage(error.message, 'error'); } });
  document.getElementById('membershipType').addEventListener('input', () => syncMemberControl());
  document.getElementById('membershipType').addEventListener('change', () => syncMemberControl());
  document.getElementById('membershipAthlete').addEventListener('change', () => syncMemberControl());
  document.getElementById('cancelMembershipEdit').addEventListener('click', resetMembershipForm);
  document.getElementById('cancelMembershipTypeEdit').addEventListener('click', resetMembershipTypeForm);
  membershipsTable.addEventListener('click', async (event) => { const editId = Number(event.target.getAttribute('data-membership-edit')); if (editId) { const membership = state.memberships.find((item) => item.id_membership === editId); document.getElementById('membershipType').value = membership.id_type; document.getElementById('membershipAthlete').value = membership.id_athlete; document.getElementById('membershipStatus').value = membership.id_status; document.getElementById('membershipStart').value = membership.start_date; document.getElementById('membershipEnd').value = membership.end_date; syncMemberControl(membership.member_ids || [membership.id_athlete]); state.editingMembershipId = editId; document.getElementById('membershipFormTitle').textContent = `Editar membresía #${editId}`; document.getElementById('membershipSubmit').textContent = 'Guardar cambios'; document.getElementById('cancelMembershipEdit').classList.remove('hidden'); return; } const id = Number(event.target.getAttribute('data-membership-delete')); if (id && window.confirm('¿Eliminar esta membresía?')) { try { await request(`/memberships/${id}`, { method: 'DELETE' }); await refresh(); showMessage('Membresía eliminada.', 'success'); } catch (error) { showMessage(error.message, 'error'); } } });
  membershipTypesTable.addEventListener('click', (event) => { const id = Number(event.target.getAttribute('data-type-edit')); if (!id) return; const type = state.membershipTypes.find((item) => item.id_type === id); document.getElementById('membershipTypeName').value = type.name; document.getElementById('membershipTypeDescription').value = type.description || ''; document.getElementById('membershipPrice').value = type.price || 0; document.getElementById('membershipPlanKind').value = type.plan_kind || 'individual'; document.getElementById('membershipMaxMembers').value = type.max_members || 1; state.editingTypeId = id; document.getElementById('membershipTypeFormTitle').textContent = `Editar tipo: ${type.name}`; document.getElementById('membershipTypeSubmit').textContent = 'Guardar cambios'; document.getElementById('cancelMembershipTypeEdit').classList.remove('hidden'); });
  document.getElementById('membershipsSearch').addEventListener('input', renderMemberships);
  refresh().then(() => showMessage('Datos cargados correctamente.', 'success')).catch((error) => showMessage(error.message, 'error'));
});