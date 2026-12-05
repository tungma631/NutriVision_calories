(() => {
  const app = window.NutriVision; let chart;
  const dashboardDate=document.querySelector('#dashboard-date');if(dashboardDate)dashboardDate.textContent=new Date(`${dashboardDate.dataset.date}T12:00:00`).toLocaleDateString(app.locale(),{dateStyle:'full'});
  async function load(period = 'week') {
    try {
      const data = await app.api(`/api/meals/dashboard?period=${period}`); renderKpis(data); renderMeals(data.today.meals); renderWeights(data.weights); renderChart(data.chart, period);
    } catch (error) { app.toast(error.message, 'error'); }
  }
  function renderKpis(data) {
    const today = data.today, pct = Math.min(1, today.consumed / today.target);
    document.querySelector('#today-consumed').textContent = app.number(today.consumed); document.querySelector('#today-target').textContent = `/ ${app.number(today.target)} kcal`;
    document.querySelector('#intake-ring').style.strokeDashoffset = 307.8 * (1 - pct); document.querySelector('#remaining-kcal').textContent = app.number(today.remaining);
    const over = today.consumed > today.target; const badge = document.querySelector('#budget-badge'); badge.textContent = over ? 'Over Target' : 'On Track'; badge.classList.toggle('badge-rose', over);
    const colors = {protein:'#3B82F6',carbs:'#F59E0B',fat:'#8B5CF6'};
    document.querySelector('#macro-stack').innerHTML = Object.keys(colors).map(key => `<div class="macro"><div><span>${key[0].toUpperCase()+key.slice(1)}</span><b>${app.number(today.macros[key],1)}g <em>/ ${app.number(data.targets[key])}g</em></b></div><div class="progress"><i style="width:${Math.min(100,today.macros[key]/data.targets[key]*100)}%;background:${colors[key]}"></i></div></div>`).join('');
  }
  function renderMeals(meals) {
    document.querySelector('#meal-summary').textContent = `${meals.length} meals · ${app.number(meals.reduce((a,m)=>a+m.total_kcal,0))} kcal total`;
    document.querySelector('#today-meals').innerHTML = meals.length ? meals.map(meal => `<div class="meal-row"><img src="${app.escape(meal.image_path || '/static/img/nutrivision-meal.png')}" alt=""><div class="meal-main"><div><span class="badge ${meal.meal_type==='snack'?'badge-amber':'badge-blue'}">${app.escape(meal.meal_type)}</span><span class="meal-time">${new Date(meal.created_at).toLocaleTimeString(app.locale(), {hour:'numeric',minute:'2-digit'})}</span></div><strong>${app.escape(meal.items.map(i=>i.food_name).join(', '))}</strong></div><span class="badge">${meal.items.some(i=>i.source_type==='AI_FALLBACK')?'AI FALLBACK':'DB MATCH'}</span><b class="meal-kcal">${app.number(meal.total_kcal)} <small>kcal</small></b><a class="icon-btn" href="/history"><i data-lucide="chevron-right"></i></a></div>`).join('') : '<div class="empty-state">No meals logged today. Scan your first meal to begin.</div>'; app.icons();
  }
  function renderChart(points, period) {
    const labels = points.map(p => p.label || (period==='month' ? new Date(`${p.date}T00:00:00`).getDate() : new Date(`${p.date}T00:00:00`).toLocaleDateString(app.locale(), {weekday:'short'})));
    if (chart) chart.destroy();
    chart = new Chart(document.querySelector('#calorie-chart'), {type:'bar',data:{labels,datasets:[{label:'Calories',data:points.map(p=>p.kcal),backgroundColor:points.map(p=>p.kcal>p.target?'#F59E0B':'#10B981'),borderRadius:6,maxBarThickness:35},{type:'line',label:'Target',data:points.map(p=>p.target),borderColor:'#94A3B8',borderDash:[5,5],borderWidth:1,pointRadius:0}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:{backgroundColor:'#0F172A',padding:10}},scales:{x:{grid:{display:false},border:{display:false},ticks:{color:'#64748B',font:{size:9}}},y:{beginAtZero:true,grid:{color:'#F1F5F9'},border:{display:false},ticks:{color:'#94A3B8',font:{size:9}}}}}});
    const qualifying = points.filter(p => p.kcal && Math.abs(p.kcal-p.target)/p.target <= .1).length; document.querySelector('#streak-value').textContent = qualifying;
    document.querySelector('#day-dots').innerHTML = points.slice(-7).map((p,i)=>`<span class="${p.kcal&&Math.abs(p.kcal-p.target)/p.target<=.1?'done':''}">${p.kcal&&Math.abs(p.kcal-p.target)/p.target<=.1?'<i data-lucide="check"></i>':'SMTWTFS'[i]}</span>`).join(''); app.icons();
  }
  function renderWeights(weights) {
    if (!weights.length) return; const first=weights[0], last=weights.at(-1); document.querySelector('#weight-now').textContent=app.number(last.weight,1); document.querySelector('#weight-input').value=last.weight;
    const delta=last.weight-first.weight; document.querySelector('#weight-change').textContent=`${delta<=0?'↓':'↑'} ${Math.abs(delta).toFixed(1)} kg`;
    const recent=weights.slice(-4), min=Math.min(...recent.map(w=>w.weight))-0.3,max=Math.max(...recent.map(w=>w.weight))+0.3;
    const pts=recent.map((w,i)=>[10+i*(400/Math.max(1,recent.length-1)),20+(max-w.weight)/(max-min)*90]); const d=pts.map((p,i)=>`${i?'L':'M'}${p[0]} ${p[1]}`).join(' ');
    document.querySelector('#weight-spark').innerHTML=`<defs><linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#10B981" stop-opacity=".2"/><stop offset="1" stop-color="#10B981" stop-opacity="0"/></linearGradient></defs><path d="${d} L410 140 L10 140Z" fill="url(#fade)"/><path d="${d}" fill="none" stroke="#10B981" stroke-width="3"/>${pts.map(p=>`<circle cx="${p[0]}" cy="${p[1]}" r="4" fill="white" stroke="#10B981" stroke-width="3"/>`).join('')}`;
    document.querySelector('#weight-labels').innerHTML=recent.map(w=>`<span>${new Date(`${w.date}T00:00:00`).toLocaleDateString(app.locale(),{month:'short',day:'numeric'})}</span>`).join('');
  }
  document.querySelector('#chart-period').addEventListener('click', e => { const b=e.target.closest('button'); if(!b)return; document.querySelectorAll('#chart-period button').forEach(x=>x.classList.toggle('active',x===b)); load(b.dataset.period); });
  const dialog=document.querySelector('#weight-dialog'); document.querySelector('#log-weight').addEventListener('click',()=>dialog.showModal());
  document.querySelector('#save-weight').addEventListener('click',async e=>{e.preventDefault();const value=+document.querySelector('#weight-input').value;if(value<25||value>300)return app.toast('Enter a weight from 25 to 300 kg.','error');try{await app.api('/api/profile/weight',{method:'POST',body:JSON.stringify({weight_kg:value})});dialog.close();app.toast('Weight saved.');load();}catch(error){app.toast(error.message,'error')}});
  load();
})();
