(() => {
  const app = window.NutriVision = window.NutriVision || {};

  app.escape = (value = '') => String(value).replace(/[&<>'"]/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[char]));
  app.number = (value, digits = 0) => Number(value || 0).toLocaleString(undefined, {maximumFractionDigits: digits});
  app.api = async (url, options = {}) => {
    const {timeoutMs = 45000, ...requestOptions} = options;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), timeoutMs);
    const init = {...requestOptions, signal: requestOptions.signal || controller.signal, headers: {...(requestOptions.headers || {})}};
    if (init.body && !(init.body instanceof FormData)) init.headers['Content-Type'] = 'application/json';
    try {
      const response = await fetch(url, init);
      if (!response.ok) {
        let message = `Request failed (${response.status})`;
        try { const body = await response.json(); message = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail || body); } catch (_) {}
        throw new Error(message);
      }
      return response.status === 204 ? null : response.json();
    } catch (error) {
      if (error.name === 'AbortError') throw new Error('The request timed out. Check your Internet connection and try again.');
      throw error;
    } finally {
      clearTimeout(timeout);
    }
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

  let aiSettings = {configured: document.body.dataset.aiConfigured === 'true', masked_key: '', model_name: 'gemini-3.5-flash-lite'};
  const aiDialog = document.querySelector('#ai-settings-dialog');
  const apiKeyInput = document.querySelector('#gemini-api-key');
  const modelInput = document.querySelector('#gemini-model');
  const demoToggle = document.querySelector('#demo-toggle');
  function renderAIState() {
    document.body.dataset.aiConfigured = String(aiSettings.configured);
    const state = document.querySelector('#ai-key-state');
    if (state) state.textContent = aiSettings.configured ? 'Configured' : 'Add key';
    const summary = document.querySelector('#gemini-key-summary');
    if (summary) summary.textContent = aiSettings.configured ? `API key configured (${aiSettings.masked_key})` : 'No API key configured.';
    document.querySelector('#clear-ai-key').hidden = !aiSettings.configured;
    const demo = demoToggle?.classList.contains('on') ?? true;
    const status = document.querySelector('#api-status');
    if (status) {
      status.classList.toggle('offline', demo || !aiSettings.configured);
      status.querySelector('span').textContent = demo ? 'Demo fallback ready' : (aiSettings.configured ? 'Gemini API: Configured' : 'Gemini API key required');
    }
  }
  async function loadAISettings() {
    try { aiSettings = await app.api('/api/profile/ai-settings'); renderAIState(); }
    catch (_) { renderAIState(); }
  }
  async function openAISettings() {
    await loadAISettings();
    apiKeyInput.value = ''; apiKeyInput.type = 'password';
    apiKeyInput.placeholder = aiSettings.configured ? 'Enter a new key to replace the saved key' : 'Paste your API key';
    modelInput.value = aiSettings.model_name || 'gemini-3.5-flash-lite';
    aiDialog.showModal(); app.icons();
  }

  document.querySelector('#mobile-menu')?.addEventListener('click', () => document.querySelector('#sidebar')?.classList.toggle('open'));
  demoToggle?.addEventListener('click', async event => {
    const button = event.currentTarget; const next = !button.classList.contains('on');
    if (!next && !aiSettings.configured) { await openAISettings(); app.toast('Add a Gemini API key before disabling Demo Mode.', 'error'); return; }
    try {
      await app.api('/api/profile/mode', {method: 'PUT', body: JSON.stringify({demo_mode: next})});
      button.classList.toggle('on', next); button.setAttribute('aria-pressed', String(next)); document.body.dataset.demoMode = String(next);
      document.querySelector('#demo-badge').hidden = !next;
      renderAIState();
      app.toast(next ? 'Demo Mode enabled' : 'Live Gemini mode enabled');
    } catch (error) { app.toast(error.message, 'error'); }
  });
  document.querySelector('#ai-settings-open')?.addEventListener('click', openAISettings);
  document.querySelector('#close-ai-settings')?.addEventListener('click', () => aiDialog.close());
  document.querySelector('#gemini-key-toggle')?.addEventListener('click', event => {
    const visible = apiKeyInput.type === 'text'; apiKeyInput.type = visible ? 'password' : 'text';
    event.currentTarget.innerHTML = `<i data-lucide="${visible ? 'eye' : 'eye-off'}"></i>`;
    event.currentTarget.setAttribute('aria-label', visible ? 'Show API key' : 'Hide API key'); app.icons();
  });
  document.querySelector('#save-ai-settings')?.addEventListener('click', async event => {
    if (!apiKeyInput.reportValidity() || !modelInput.reportValidity()) return;
    const button = event.currentTarget; app.loading(button, true, 'Saving…');
    try {
      aiSettings = await app.api('/api/profile/ai-settings', {method: 'PUT', body: JSON.stringify({api_key: apiKeyInput.value.trim(), model_name: modelInput.value.trim()})});
      renderAIState(); aiDialog.close(); app.toast('Gemini API key saved securely.');
    } catch (error) { app.toast(error.message, 'error'); }
    finally { app.loading(button, false); }
  });
  document.querySelector('#test-ai-key')?.addEventListener('click', async event => {
    const button = event.currentTarget; app.loading(button, true, 'Testing…');
    try { const result = await app.api('/api/profile/ai-settings/test', {method: 'POST', timeoutMs: 20000}); app.toast(result.message); }
    catch (error) { app.toast(error.message, 'error'); }
    finally { app.loading(button, false); }
  });
  document.querySelector('#clear-ai-key')?.addEventListener('click', async () => {
    if (!await app.confirm({title: 'Remove Gemini API Key?', message: 'Live AI will be unavailable until you add another key.', action: 'Remove Key'})) return;
    try {
      aiSettings = await app.api('/api/profile/ai-settings', {method: 'DELETE'});
      if (!demoToggle.classList.contains('on')) {
        await app.api('/api/profile/mode', {method: 'PUT', body: JSON.stringify({demo_mode: true})});
        demoToggle.classList.add('on'); demoToggle.setAttribute('aria-pressed', 'true'); document.querySelector('#demo-badge').hidden = false;
      }
      renderAIState(); aiDialog.close(); app.toast('Gemini API key removed.');
    } catch (error) { app.toast(error.message, 'error'); }
  });
  loadAISettings();
  app.icons();
})();
