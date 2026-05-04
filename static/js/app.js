const showMessage = (selector, message, isError = false) => {
  const element = document.querySelector(selector);
  if (!element) return;
  element.textContent = message;
  element.style.color = isError ? '#c62828' : '#0b4b8e';
};

const apiRequest = async (url, payload, method = 'POST') => {
  const options = {
    method,
    headers: {
      'Content-Type': 'application/json',
    },
  };
  if (payload) options.body = JSON.stringify(payload);

  const response = await fetch(url, options);
  return response.json().then((data) => ({ status: response.status, data }));
};

if (document.getElementById('login-form')) {
  document.getElementById('login-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    const form = event.target;
    const email = form.email.value.trim();
    const password = form.password.value;
    const remember = form.remember.checked;

    const { status, data } = await apiRequest('/login', { email, password, remember });
    if (status === 200) {
      showMessage('#login-message', 'Login successful. Redirecting...');
      window.location.href = '/dashboard.html';
    } else {
      showMessage('#login-message', data.error || 'Login failed.', true);
    }
  });
}

if (document.getElementById('signup-form')) {
  document.getElementById('signup-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    const form = event.target;
    const full_name = form.full_name.value.trim();
    const email = form.email.value.trim();
    const password = form.password.value;
    const confirm_password = form.confirm_password.value;

    const { status, data } = await apiRequest('/signup', { full_name, email, password, confirm_password });
    if (status === 201) {
      showMessage('#login-message', 'Signup successful! Please log in.');
      form.reset();
    } else {
      showMessage('#login-message', data.error || 'Signup failed.', true);
    }
  });
}

if (document.getElementById('reset-form')) {
  document.getElementById('reset-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    const form = event.target;
    const email = form.email.value.trim();
    const { status, data } = await apiRequest('/reset-password', { email });
    showMessage('#login-message', data.message || 'Reset request sent.');
    if (status === 200) form.reset();
  });
}

const renderOpportunity = (opportunity) => {
  const card = document.createElement('div');
  card.className = 'opportunity-card';
  card.innerHTML = `
    <h3>${opportunity.name}</h3>
    <p><strong>Category:</strong> ${opportunity.category}</p>
    <p><strong>Duration:</strong> ${opportunity.duration}</p>
    <p><strong>Start Date:</strong> ${opportunity.start_date}</p>
    <p><strong>Max Applicants:</strong> ${opportunity.max_applicants}</p>
    <p><strong>Skills:</strong> ${opportunity.skills}</p>
    <p><strong>Future Opportunities:</strong> ${opportunity.future_opportunities}</p>
    <p>${opportunity.description}</p>
    <div class="actions">
      <button type="button" data-action="edit" data-id="${opportunity.id}">Edit</button>
      <button type="button" data-action="delete" data-id="${opportunity.id}">Delete</button>
    </div>
  `;
  return card;
};

const loadOpportunities = async () => {
  const list = document.getElementById('opportunity-list');
  if (!list) return;

  const { status, data } = await apiRequest('/api/opportunities', null, 'GET');
  if (status !== 200) {
    showMessage('#dashboard-message', data.error || 'Unable to load opportunities.', true);
    return;
  }

  list.innerHTML = '';
  if (!data.data.length) {
    list.textContent = 'No opportunities found. Add one above.';
    return;
  }

  data.data.forEach((item) => list.appendChild(renderOpportunity(item)));
};

const populateForm = (opportunity) => {
  const form = document.getElementById('opportunity-form');
  form.opportunity_id.value = opportunity.id;
  form.name.value = opportunity.name;
  form.duration.value = opportunity.duration;
  form.start_date.value = opportunity.start_date;
  form.description.value = opportunity.description;
  form.skills.value = opportunity.skills;
  form.category.value = opportunity.category;
  form.future_opportunities.value = opportunity.future_opportunities;
  form.max_applicants.value = opportunity.max_applicants;
};

if (document.getElementById('opportunity-form')) {
  document.getElementById('opportunity-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    const form = event.target;
    const opportunity_id = form.opportunity_id.value;
    const payload = {
      name: form.name.value.trim(),
      duration: form.duration.value.trim(),
      start_date: form.start_date.value,
      description: form.description.value.trim(),
      skills: form.skills.value.trim(),
      category: form.category.value,
      future_opportunities: form.future_opportunities.value.trim(),
      max_applicants: form.max_applicants.value,
    };

    const method = opportunity_id ? 'PUT' : 'POST';
    const url = opportunity_id ? `/api/opportunities/${opportunity_id}/edit` : '/api/opportunities';
    const { status, data } = await apiRequest(url, payload, method);
    if (status === 200 || status === 201) {
      showMessage('#dashboard-message', opportunity_id ? 'Opportunity updated.' : 'Opportunity created.');
      form.reset();
      loadOpportunities();
    } else {
      showMessage('#dashboard-message', data.error || 'Could not save opportunity.', true);
    }
  });
}

if (document.getElementById('clear-form')) {
  document.getElementById('clear-form').addEventListener('click', () => {
    document.getElementById('opportunity-form').reset();
    document.getElementById('opportunity-form').opportunity_id.value = '';
    showMessage('#dashboard-message', 'Form cleared.');
  });
}

if (document.getElementById('opportunity-list')) {
  document.getElementById('opportunity-list').addEventListener('click', async (event) => {
    const button = event.target.closest('button');
    if (!button) return;

    const action = button.dataset.action;
    const id = button.dataset.id;
    if (action === 'edit') {
      const { status, data } = await apiRequest(`/api/opportunities/${id}`, null, 'GET');
      if (status === 200) {
        populateForm(data.data);
        showMessage('#dashboard-message', 'Loaded opportunity for editing.');
      } else {
        showMessage('#dashboard-message', data.error || 'Unable to load record.', true);
      }
    }

    if (action === 'delete') {
      const confirmed = window.confirm('Delete this opportunity?');
      if (!confirmed) return;
      const { status, data } = await apiRequest(`/api/opportunities/${id}`, null, 'DELETE');
      if (status === 200) {
        showMessage('#dashboard-message', data.message || 'Deleted successfully.');
        loadOpportunities();
      } else {
        showMessage('#dashboard-message', data.error || 'Delete failed.', true);
      }
    }
  });
}

if (document.getElementById('logout-button')) {
  document.getElementById('logout-button').addEventListener('click', async () => {
    const { status, data } = await apiRequest('/logout', null, 'POST');
    if (status === 200) {
      window.location.href = '/login.html';
    } else {
      showMessage('#dashboard-message', data.error || 'Logout failed.', true);
    }
  });
}

if (window.location.pathname === '/dashboard.html') {
  loadOpportunities();
}
