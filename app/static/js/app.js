(() => {
  const app = window.NutriVision = window.NutriVision || {};

  app.escape = (value = '') => String(value).replace(/[&<>'"]/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[char]));
  app.number = (value, digits = 0) => Number(value || 0).toLocaleString(undefined, {maximumFractionDigits: digits});
  app.api = async (url, options = {}) => {
    const init = {...options, headers: {...(options.headers || {})}};
    if (init.body && !(init.body instanceof FormData)) init.headers['Content-Type'] = 'application/json';
    const response = await fetch(url, init);
    if (!response.ok) {
      let message = `Request failed (${response.status})`;
      try { const body = await response.json(); message = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail || body); } catch (_) {}
      throw new Error(message);
    }
    return response.status === 204 ? null : response.json();
  };
  app.toast = (message, tone = 'success') => {
    const toast = document.createElement('div'); toast.className = `toast ${tone}`;
    toast.innerHTML = `<i></i><span>${app.escape(message)}</span>`;
    document.querySelector('#toast-container')?.append(toast);
    setTimeout(() => toast.remove(), 3800);
  };
  app.loading = (button, active, text = 'Working…') => {
    if (!button) return;
    if (active) { button.dataset.original = button.innerHTML; button.disabled = true; button.innerHTML = `<span class="spinner"></span><span>${app.escape(text)}</span>`; }
    else { button.disabled = false; if (button.dataset.original) button.innerHTML = button.dataset.original; app.icons(); }
  };
  app.icons = () => { if (window.lucide) window.lucide.createIcons({attrs: {'stroke-width': 1.7}}); };
  app.confirm = ({title = 'Are you sure?', message, action = 'Confirm'}) => new Promise(resolve => {
    const dialog = document.querySelector('#confirm-dialog');
    dialog.querySelector('#confirm-title').textContent = title;
    dialog.querySelector('#confirm-message').innerHTML = message;
    const actionButton = dialog.querySelector('#confirm-action'); actionButton.querySelector('span').textContent = action;
    const cancel = dialog.querySelector('[value=cancel]');
    const cleanup = value => { actionButton.onclick = null; cancel.onclick = null; dialog.close(); resolve(value); };
    actionButton.onclick = () => cleanup(true); cancel.onclick = () => cleanup(false);
    dialog.showModal();
  });

  document.querySelector('#mobile-menu')?.addEventListener('click', () => document.querySelector('#sidebar')?.classList.toggle('open'));
  document.querySelector('#demo-toggle')?.addEventListener('click', async event => {
    const button = event.currentTarget; const next = !button.classList.contains('on');
    try {
      await app.api('/api/profile/mode', {method: 'PUT', body: JSON.stringify({demo_mode: next})});
      button.classList.toggle('on', next); button.setAttribute('aria-pressed', String(next)); document.body.dataset.demoMode = String(next);
      const status = document.querySelector('#api-status'); status.classList.toggle('offline', next); status.querySelector('span').textContent = next ? 'Demo fallback ready' : 'Gemini API: Connected';
      document.querySelector('#demo-badge').hidden = !next;
      app.toast(next ? 'Demo Mode enabled' : 'Live Gemini mode enabled');
    } catch (error) { app.toast(error.message, 'error'); }
  });
  app.icons();
})();
