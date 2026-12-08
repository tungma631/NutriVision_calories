(() => {
  const app = window.NutriVision;
  const fileInput = document.querySelector('#meal-photo');
  const dropZone = document.querySelector('#drop-zone');
  const preview = document.querySelector('#photo-preview');
  const empty = document.querySelector('#drop-empty');
  const shade = dropZone.querySelector('.photo-shade');
  const ready = document.querySelector('#image-ready');
  const analyzeButton = document.querySelector('#analyze-button');
  const saveButton = document.querySelector('#save-meal');
  const stack = document.querySelector('#food-stack');
  let selectedFile = null, imagePath = null, foods = [], references = [];

  const choose = () => fileInput.click();
  document.querySelector('#replace-photo').addEventListener('click', choose);
  dropZone.addEventListener('click', event => { if (!event.target.closest('button')) choose(); });
  fileInput.addEventListener('change', () => setFile(fileInput.files[0]));
  ['dragenter','dragover'].forEach(type => dropZone.addEventListener(type, event => { event.preventDefault(); dropZone.classList.add('dragover'); }));
  ['dragleave','drop'].forEach(type => dropZone.addEventListener(type, event => { event.preventDefault(); dropZone.classList.remove('dragover'); }));
  dropZone.addEventListener('drop', event => setFile(event.dataTransfer.files[0]));

  function setFile(file) {
    if (!file) return;
    if (!['image/jpeg','image/png','image/webp'].includes(file.type) || file.size > 5 * 1024 * 1024) { app.toast('Choose a JPG, PNG, or WEBP image under 5 MB.', 'error'); return; }
    selectedFile = file; preview.src = URL.createObjectURL(file); preview.hidden = false; empty.hidden = true; shade.hidden = false; ready.hidden = false;
    document.querySelector('#photo-button-label').textContent = 'Replace Photo'; analyzeButton.disabled = false; setSteps(0, true);
  }
  function setSteps(active, complete = false) {
    const container = document.querySelector('#analysis-steps'); container.classList.toggle('loading', !complete);
    [...container.querySelectorAll('.step')].forEach((step, index) => {
      step.classList.toggle('active', !complete && index === active); step.classList.toggle('done', complete || index < active);
      step.querySelector('small').textContent = `${index + 1}. ${complete || index < active ? 'COMPLETED' : index === active ? 'IN PROGRESS' : 'WAITING'}`;
    });
  }

  analyzeButton.addEventListener('click', async () => {
    if (!selectedFile) return;
    app.loading(analyzeButton, true, 'Analyzing meal…'); setSteps(0); const timer1 = setTimeout(() => setSteps(1), 350); const timer2 = setTimeout(() => setSteps(2), 950);
    const requestLanguage = document.documentElement.lang.toLowerCase().startsWith('vi') ? 'vi' : 'en';
    const form = new FormData(); form.append('file', selectedFile); form.append('portion_hint', document.querySelector('#portion-hint').value); form.append('meal_type', document.querySelector('#meal-type').value); form.append('meal_date', document.querySelector('#meal-date').value); form.append('demo_mode', document.body.dataset.demoMode); form.append('language', requestLanguage);
    try {
      const result = await app.api('/api/meals/analyze', {method: 'POST', body: form, timeoutMs: 60000}); foods = result.items; imagePath = result.image_path; setSteps(3, true); render();
      if (result.fallback_reason) app.toast(`${result.fallback_reason} Demo fallback was used.`, 'error');
      else app.toast(result.demo_mode ? 'Meal analyzed with deterministic Demo Mode.' : 'Meal analyzed with Gemini AI.');
    } catch (error) { app.toast(error.message, 'error'); setSteps(0, true); }
    finally { clearTimeout(timer1); clearTimeout(timer2); app.loading(analyzeButton, false); }
  });

  function recalc(food) {
    const factor = Number(food.portion_grams) / 100; const per = food.per_100g || {};
    food.estimated_kcal = +(Number(per.kcal || 100) * factor).toFixed(1); food.protein_g = +(Number(per.protein || 0) * factor).toFixed(1);
    food.carbs_g = +(Number(per.carbs || 0) * factor).toFixed(1); food.fat_g = +(Number(per.fat || 0) * factor).toFixed(1);
  }
  function totals() { return foods.reduce((sum, f) => ({kcal: sum.kcal + +f.estimated_kcal, protein: sum.protein + +f.protein_g, carbs: sum.carbs + +f.carbs_g, fat: sum.fat + +f.fat_g}), {kcal:0,protein:0,carbs:0,fat:0}); }
  function render() {
    stack.innerHTML = foods.map((f, index) => `<div class="food-item" data-index="${index}"><div class="food-top"><div><input class="food-name-input" list="food-reference-options" value="${app.escape(f.food_name)}" aria-label="Food name"><div><span class="badge ${f.source_type === 'AI_FALLBACK' ? 'badge-amber' : ''}">${f.source_type === 'DB_MATCH' ? 'Nutrition DB' : 'AI Fallback'}</span><span class="confidence">${Math.round(f.confidence*100)}% confidence</span></div></div><button class="trash" data-action="delete" aria-label="Delete ${app.escape(f.food_name)}"><i data-lucide="trash-2"></i></button></div><div class="food-bottom"><div class="portion"><button data-action="minus">−</button><input type="number" min="1" max="5000" value="${f.portion_grams}" aria-label="Portion grams"><button data-action="plus">+</button><span>g</span><select class="unit-select" aria-label="Portion unit">${['serving','bowl','cup','piece','slice','fillet','gram'].map(u=>`<option value="${u}" ${String(f.unit_label||'serving').toLowerCase().includes(u)?'selected':''}>${u}</option>`).join('')}</select></div><div class="food-nutrition"><strong>${app.number(f.estimated_kcal,1)} kcal</strong><span>P: ${app.number(f.protein_g,1)}g · C: ${app.number(f.carbs_g,1)}g · F: ${app.number(f.fat_g,1)}g</span></div></div></div>`).join('');
    const total = totals(); document.querySelector('#food-count').textContent = `(${foods.length})`; document.querySelector('#total-kcal').textContent = `${app.number(total.kcal,1)} kcal`;
    document.querySelector('#total-macros').innerHTML = `P: ${app.number(total.protein,1)}g &nbsp;|&nbsp; C: ${app.number(total.carbs,1)}g &nbsp;|&nbsp; F: ${app.number(total.fat,1)}g`; saveButton.disabled = !foods.length; app.icons();
  }
  stack.addEventListener('click', event => {
    const item = event.target.closest('.food-item'); const action = event.target.closest('[data-action]')?.dataset.action; if (!item || !action) return;
    const index = +item.dataset.index;
    if (action === 'delete') foods.splice(index, 1); else { foods[index].portion_grams = Math.min(5000, Math.max(1, +foods[index].portion_grams + (action === 'plus' ? 10 : -10))); recalc(foods[index]); }
    render();
  });
  stack.addEventListener('change', event => {
    const item = event.target.closest('.food-item'); if (!item) return; const food = foods[+item.dataset.index];
    if (event.target.matches('input[type=number]')) { food.portion_grams = Math.min(5000, Math.max(1, +event.target.value)); recalc(food); }
    if (event.target.matches('.food-name-input')) { const name=event.target.value.trim() || 'Food item',ref=references.find(r=>r.food_name.toLowerCase()===name.toLowerCase());food.food_name=name;if(ref){food.ref_id=ref.id;food.source_type='DB_MATCH';food.per_100g=ref.per_100g;food.unit_label=ref.unit;food.portion_grams=ref.grams_per_unit;recalc(food)}else{food.ref_id=null;food.source_type='AI_FALLBACK'} }
    if (event.target.matches('.unit-select')) { food.unit_label=event.target.value;const ref=references.find(r=>r.id===food.ref_id);if(ref&&event.target.value===ref.unit){food.portion_grams=ref.grams_per_unit;recalc(food)} }
    render();
  });
  document.querySelector('#add-food').addEventListener('click', () => { foods.push({food_name:'New Food Item', portion_grams:100, unit_label:'serving', confidence:1, source_type:'AI_FALLBACK', per_100g:{kcal:100,protein:5,carbs:10,fat:4}, estimated_kcal:100,protein_g:5,carbs_g:10,fat_g:4}); render(); });
  saveButton.addEventListener('click', async () => {
    app.loading(saveButton, true, 'Saving meal…');
    try {
      const payload = {meal_date: document.querySelector('#meal-date').value, meal_type: document.querySelector('#meal-type').value, image_path: imagePath, note: document.querySelector('#portion-hint').value, items: foods.map(f => ({food_name:f.food_name,ref_id:f.ref_id,portion_grams:+f.portion_grams,unit_label:f.unit_label,confidence:f.confidence,source_type:f.source_type,per_100g:f.per_100g}))};
      const meal = await app.api('/api/meals', {method:'POST',body:JSON.stringify(payload)}); app.toast(`Meal saved: ${app.number(meal.total_kcal,1)} kcal`); setTimeout(() => location.href='/history', 700);
    } catch (error) { app.toast(error.message, 'error'); app.loading(saveButton, false); }
  });
  app.api('/api/meals/references').then(data=>{references=data;document.querySelector('#food-reference-options').innerHTML=data.map(r=>`<option value="${app.escape(r.food_name)}">${app.escape(r.unit)} · ${app.number(r.per_100g.kcal)} kcal/100g</option>`).join('')}).catch(()=>{});
})();
