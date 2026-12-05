import { useState, type ReactNode } from 'react'

type Screen = 'dashboard' | 'scan' | 'planner' | 'history' | 'profile'
type IconName =
  | 'grid'
  | 'camera'
  | 'calendar'
  | 'history'
  | 'user'
  | 'sparkles'
  | 'flame'
  | 'download'
  | 'search'
  | 'trash'
  | 'eye'
  | 'plus'
  | 'chevron'
  | 'info'
  | 'check'
  | 'leaf'
  | 'weight'

const iconPaths: Record<IconName, ReactNode> = {
  grid: <><rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/></>,
  camera: <><path d="M14.5 4 16 7h3a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2h3l1.5-3z"/><circle cx="12" cy="13" r="4"/></>,
  calendar: <><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/></>,
  history: <><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5M12 7v5l3 2"/></>,
  user: <><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></>,
  sparkles: <><path d="m12 3-1 3a5 5 0 0 1-3 3l-3 1 3 1a5 5 0 0 1 3 3l1 3 1-3a5 5 0 0 1 3-3l3-1-3-1a5 5 0 0 1-3-3z"/><path d="m19 16-.5 1.5L17 18l1.5.5L19 20l.5-1.5L21 18l-1.5-.5z"/></>,
  flame: <path d="M12 22c4.4 0 7-3.1 7-7.2 0-3-1.7-5.9-4.7-8.8.1 2.3-.8 3.8-2.2 4.7.1-3.7-1.8-6.3-4.3-8.2.2 4-2.8 6.2-2.8 10.6C5 18 7.9 22 12 22z"/>,
  download: <><path d="M12 3v12m0 0 4-4m-4 4-4-4"/><path d="M4 18v3h16v-3"/></>,
  search: <><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></>,
  trash: <><path d="M4 7h16M9 7V4h6v3M7 7l1 14h8l1-14M10 11v6M14 11v6"/></>,
  eye: <><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12z"/><circle cx="12" cy="12" r="2.5"/></>,
  plus: <path d="M12 5v14M5 12h14"/>,
  chevron: <path d="m9 18 6-6-6-6"/>,
  info: <><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7h.01"/></>,
  check: <path d="m5 12 4 4L19 6"/>,
  leaf: <><path d="M20 4C12 4 6 8 6 15c4 1 10 0 14-11Z"/><path d="M4 21c2-6 6-9 12-12"/></>,
  weight: <><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M8 10a4 4 0 0 1 8 0M12 10l2-2"/></>,
}

function Icon({ name, size = 18 }: { name: IconName; size?: number }) {
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden>{iconPaths[name]}</svg>
}

function Button({ children, variant = 'primary', icon, onClick }: { children: ReactNode; variant?: 'primary' | 'outline' | 'danger' | 'ghost'; icon?: IconName; onClick?: () => void }) {
  return <button className={`btn btn-${variant}`} onClick={onClick}>{icon && <Icon name={icon} size={17}/>}<span>{children}</span></button>
}

function PageHeader({ title, subtitle, children }: { title: string; subtitle?: string; children?: ReactNode }) {
  return <header className="page-header"><div><h1>{title}</h1>{subtitle && <p>{subtitle}</p>}</div><div className="header-actions">{children}</div></header>
}

function Badge({ children, tone = 'green' }: { children: ReactNode; tone?: 'green' | 'amber' | 'blue' | 'slate' | 'rose' }) {
  return <span className={`badge badge-${tone}`}>{children}</span>
}

const nav: { id: Screen; label: string; icon: IconName }[] = [
  { id: 'dashboard', label: 'Dashboard', icon: 'grid' },
  { id: 'scan', label: 'Scan Meal', icon: 'camera' },
  { id: 'planner', label: 'Meal Planner', icon: 'calendar' },
  { id: 'history', label: 'Meal History', icon: 'history' },
  { id: 'profile', label: 'Evaluation & Profile', icon: 'user' },
]

function Sidebar({ active, setActive }: { active: Screen; setActive: (s: Screen) => void }) {
  const [demo, setDemo] = useState(true)
  return <aside className="sidebar">
    <div className="brand">
      <div className="brandmark"><Icon name="leaf" size={20}/><span className="lens"/></div>
      <span>NutriVision <b>AI</b></span>
    </div>
    <div className="nav-label">Workspace</div>
    <nav>{nav.map((item) => <button key={item.id} className={`nav-item ${active === item.id ? 'active' : ''}`} onClick={() => setActive(item.id)}><Icon name={item.icon}/><span>{item.label}</span>{item.id === 'scan' && <small>AI</small>}</button>)}</nav>
    <div className="sidebar-bottom">
      <div className="system-card">
        <div className="status"><i/>Gemini API: Connected</div>
        <div className="demo-row"><span>Demo Mode</span><button aria-label="Toggle demo mode" onClick={() => setDemo(!demo)} className={`toggle ${demo ? 'on' : ''}`}><i/></button></div>
      </div>
      <div className="mini-profile">
        <div className="avatar">NV</div>
        <div><strong>Daily Target</strong><span>2,100 kcal</span></div>
        <Icon name="chevron" size={15}/>
      </div>
    </div>
  </aside>
}

function Ring() {
  return <div className="ring-wrap">
    <svg viewBox="0 0 120 120"><circle className="ring-bg" cx="60" cy="60" r="49"/><circle className="ring-fill" cx="60" cy="60" r="49"/></svg>
    <div className="ring-center"><strong>1,550</strong><span>/ 2,100 kcal</span></div>
  </div>
}

function Macro({ label, value, total, color }: { label: string; value: number; total: number; color: string }) {
  return <div className="macro"><div><span>{label}</span><b>{value}g <em>/ {total}g</em></b></div><div className="progress"><i style={{ width: `${value / total * 100}%`, background: color }}/></div></div>
}

const chartData = [
  { d: 'Mon', v: 78 }, { d: 'Tue', v: 91 }, { d: 'Wed', v: 86 }, { d: 'Thu', v: 74 }, { d: 'Fri', v: 103 }, { d: 'Sat', v: 89 }, { d: 'Sun', v: 68 },
]

function CalorieChart() {
  return <div className="chart">
    <div className="y-labels"><span>2,800</span><span>2,100</span><span>1,400</span><span>700</span><span>0</span></div>
    <div className="plot">
      <div className="gridline g1"/><div className="gridline g2 target"><span>Target: 2,100 kcal</span></div><div className="gridline g3"/><div className="gridline g4"/>
      <div className="bars">{chartData.map((x) => <div className="bar-item" key={x.d}><div className={`bar ${x.v > 100 ? 'over' : ''} ${x.d === 'Thu' ? 'selected' : ''}`} style={{ height: `${x.v * .68}%` }}>{x.d === 'Thu' && <div className="tooltip"><b>1,550 kcal</b><span>550 kcal remaining</span></div>}</div><span>{x.d}</span></div>)}</div>
    </div>
  </div>
}

const loggedMeals = [
  ['Breakfast', 'Oatmeal & Eggs', '8:10 AM', '420'],
  ['Lunch', 'Grilled Chicken Rice Bowl', '12:35 PM', '680'],
  ['Snack', 'Greek Yogurt & Banana', '3:45 PM', '210'],
]

function Dashboard({ goScan }: { goScan: () => void }) {
  const [period, setPeriod] = useState('Week')
  return <div>
    <PageHeader title="Nutrition Overview" subtitle="Thursday, Nov 26, 2026"><Button icon="camera" onClick={goScan}>Scan New Meal</Button></PageHeader>
    <div className="kpi-grid">
      <section className="card kpi"><div className="card-label">Today's Intake</div><Ring/></section>
      <section className="card kpi"><div className="card-label">Macros Breakdown</div><div className="macro-stack"><Macro label="Protein" value={98} total={150} color="#3B82F6"/><Macro label="Carbs" value={165} total={235} color="#F59E0B"/><Macro label="Fat" value={48} total={60} color="#8B5CF6"/></div></section>
      <section className="card kpi budget"><div className="card-label">Remaining Budget</div><strong>550 <small>kcal</small></strong><Badge>On Track</Badge><p>Recommended for dinner</p><div className="budget-icon"><Icon name="sparkles"/></div></section>
      <section className="card kpi streak"><div className="card-label">Adherence Streak</div><div className="flame"><Icon name="flame" size={27}/></div><strong>6 Days</strong><p>Within ±10% of daily goal</p><div className="day-dots">{['M','T','W','T','F','S','S'].map((d,i)=><span className={i < 6 ? 'done' : ''} key={i}>{i < 6 ? <Icon name="check" size={11}/> : d}</span>)}</div></section>
    </div>
    <section className="card analytics">
      <div className="card-head"><div><h2>Calorie Progress</h2><p>Your weekly intake compared to target</p></div><div className="segments">{['Day','Week','Month'].map(x=><button onClick={()=>setPeriod(x)} className={period===x?'active':''} key={x}>{x}</button>)}</div></div>
      <CalorieChart/>
    </section>
    <div className="dashboard-bottom">
      <section className="card meal-list"><div className="card-head"><div><h2>Today's Logged Meals</h2><p>3 meals · 1,310 kcal total</p></div><button className="text-btn">View history <Icon name="chevron" size={14}/></button></div>
        {loggedMeals.map((m,i)=><div className="meal-row" key={m[1]}><img src="/nutrivision-meal.png"/><div className="meal-main"><div><Badge tone={i===2?'amber':'blue'}>{m[0]}</Badge><span className="meal-time">{m[2]}</span></div><strong>{m[1]}</strong></div><Badge>DB MATCH</Badge><b className="meal-kcal">{m[3]} <small>kcal</small></b><button className="icon-btn"><Icon name="chevron" size={15}/></button></div>)}
      </section>
      <section className="card weight-card"><div className="card-head"><div><h2>Weight Trend</h2><p>Last 4 weeks</p></div><Button variant="outline" icon="plus">Log Weight</Button></div><div className="weight-now"><strong>71.1 <small>kg</small></strong><span>↓ 1.3 kg</span></div>
        <svg className="line-chart" viewBox="0 0 420 140" preserveAspectRatio="none"><defs><linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#10B981" stopOpacity=".2"/><stop offset="1" stopColor="#10B981" stopOpacity="0"/></linearGradient></defs><path d="M10 35 C70 42,80 62,135 58 S205 78,250 80 S330 106,410 98 L410 140 L10 140Z" fill="url(#fade)"/><path d="M10 35 C70 42,80 62,135 58 S205 78,250 80 S330 106,410 98" fill="none" stroke="#10B981" strokeWidth="3"/>{[[10,35],[135,58],[250,80],[410,98]].map((p,i)=><circle key={i} cx={p[0]} cy={p[1]} r="4" fill="white" stroke="#10B981" strokeWidth="3"/>)}</svg>
        <div className="week-labels"><span>Nov 2</span><span>Nov 9</span><span>Nov 16</span><span>Nov 23</span></div>
      </section>
    </div>
  </div>
}

type Food = { name: string; source: string; confidence: string; amount: number; unit: string; kcal: number; macros: string; fallback?: boolean }
const initialFoods: Food[] = [
  { name: 'Grilled Chicken Breast', source: 'USDA DB', confidence: '96%', amount: 180, unit: '1 fillet', kcal: 297, macros: 'P: 55g · C: 0g · F: 6g' },
  { name: 'Steamed White Rice', source: 'USDA DB', confidence: '94%', amount: 150, unit: '1 bowl', kcal: 195, macros: 'P: 4g · C: 42g · F: 0.4g' },
  { name: 'Steamed Broccoli', source: 'AI Fallback', confidence: '89%', amount: 100, unit: '1 cup', kcal: 35, macros: 'P: 2.8g · C: 7g · F: 0.4g', fallback: true },
]

function ScanMeal() {
  const [foods, setFoods] = useState(initialFoods)
  const [analyzing, setAnalyzing] = useState(false)
  const adjust = (i:number, d:number) => setFoods(foods.map((f,n)=>n===i ? {...f, amount: Math.max(10,f.amount+d), kcal: Math.max(1,Math.round(f.kcal*(f.amount+d)/f.amount))}:f))
  const total = foods.reduce((a,f)=>a+f.kcal,0)
  const analyze = () => { setAnalyzing(true); window.setTimeout(()=>setAnalyzing(false),1200) }
  return <div>
    <PageHeader title="AI Food Calorie Estimator" subtitle="Upload a meal photo and adjust portions for accurate nutrition tracking"/>
    <div className="scan-grid">
      <section className="card upload-card">
        <div className="image-upload"><img src="/nutrivision-meal.png"/><div className="photo-shade"/><Badge><span className="dot"/> Image ready</Badge><button className="replace"><Icon name="camera" size={15}/>Replace Photo</button></div>
        <div className="form-grid"><label>Meal Type<div className="select">Lunch <span>⌄</span></div></label><label>Date<div className="input"><span>2026-11-26</span><Icon name="calendar" size={16}/></div></label></div>
        <label>Portion Hint <em>Optional</em><input placeholder="e.g., 1 bowl of rice, 150g chicken breast"/></label>
        <Button icon="sparkles" onClick={analyze}>{analyzing ? 'Analyzing meal…' : 'Analyze with Gemini AI'}</Button>
        <div className="steps">{['Image Uploaded','AI Detected Foods','Matched Nutrition DB'].map((x,i)=><div className="step" key={x}><span><Icon name="check" size={12}/></span><div><small>{i+1}. COMPLETED</small><b>{x}</b></div>{i<2&&<i/>}</div>)}</div>
      </section>
      <section className="card detected-card">
        <div className="card-head"><div><h2>Detected Food Items <span>({foods.length})</span></h2><p>Review portions before saving your meal</p></div><Button variant="outline" icon="plus">Add Item</Button></div>
        <div className="food-stack">{foods.map((f,i)=><div className="food-item" key={f.name}>
          <div className="food-top"><div><strong>{f.name}</strong><div><Badge tone={f.fallback?'amber':'green'}>{f.source}</Badge><span className="confidence">{f.confidence} confidence</span></div></div><button className="trash" onClick={()=>setFoods(foods.filter((_,n)=>n!==i))}><Icon name="trash" size={16}/></button></div>
          <div className="food-bottom"><div className="portion"><button onClick={()=>adjust(i,-10)}>−</button><b>{f.amount}</b><button onClick={()=>adjust(i,10)}>+</button><span>g</span><div className="unit">({f.unit}) <span>⌄</span></div></div><div className="food-nutrition"><strong>{f.kcal} kcal</strong><span>{f.macros}</span></div></div>
        </div>)}</div>
        <div className="summary-bar"><div><span>Total Estimated</span><strong>{total} kcal</strong><small>P: 61.8g&nbsp;&nbsp;|&nbsp;&nbsp;C: 49g&nbsp;&nbsp;|&nbsp;&nbsp;F: 6.8g</small></div><Button icon="check">Confirm & Save Meal</Button></div>
      </section>
    </div>
  </div>
}

const plannerMeals = [
  [['Breakfast','Greek yogurt & berries','320'],['Lunch','Chicken quinoa bowl','610'],['Dinner','Salmon & greens','680']],
  [['Breakfast','Avocado egg toast','410'],['Lunch','Turkey wrap','540'],['Dinner','Beef stir fry','720']],
  [['Breakfast','Protein oatmeal','380'],['Lunch','Tuna rice bowl','590'],['Dinner','Chicken pasta','730']],
  [['Breakfast','Oatmeal & eggs','420'],['Lunch','Chicken rice bowl','680'],['Dinner','Tofu vegetable curry','650']],
  [['Breakfast','Banana pancakes','440'],['Lunch','Mediterranean bowl','570'],['Dinner','Grilled white fish','690']],
  [['Breakfast','Berry smoothie','350'],['Lunch','Chicken sandwich','620'],['Dinner','Beef pho bowl','710']],
  [['Breakfast','Eggs & sourdough','430'],['Lunch','Salmon poke bowl','650'],['Dinner','Roast chicken','700']],
]

function Planner() {
  const [view,setView]=useState('Weekly')
  const [logged,setLogged]=useState<string[]>(['0-0','1-0','3-0','3-1'])
  return <div>
    <PageHeader title="Meal Planner"><div className="segments planner-switch">{['Daily','Weekly','Monthly'].map(x=><button key={x} className={view===x?'active':''} onClick={()=>setView(x)}>{x}</button>)}</div><Button icon="sparkles">Suggest Plan with Gemini AI</Button></PageHeader>
    <section className="card summary-strip"><div><small>Weekly Plan Budget</small><b>14,700 <span>kcal</span></b></div><i/><div><small>Planned so far</small><b>12,450 <span>kcal</span></b></div><div className="date-nav"><button>‹</button><strong>Nov 23 – Nov 29, 2026</strong><button>›</button></div></section>
    <section className="week-board">{plannerMeals.map((meals,d)=><div className={`day-column ${d===3?'today':''}`} key={d}>
      <div className="day-head"><div><b>{['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][d]}</b>{d===3&&<Badge>Today</Badge>}</div><span>{23+d} Nov</span><small>{[2040,2130,1980,2100,2060,2210,1930][d].toLocaleString()} / 2,100 kcal</small><div className="day-progress"><i style={{width:`${Math.min(100,[97,100,94,100,98,100,92][d])}%`}} className={d===1||d===5?'amber':''}/></div></div>
      <div className="planned-meals">{meals.map((m,i)=>{const id=`${d}-${i}`,done=logged.includes(id);return <article className={`plan-meal ${done?'logged':''}`} key={id}><div className="meal-tag">{m[0]}</div><strong>{m[1]}</strong><span>1 serving · {m[2]} kcal</span><button onClick={()=>setLogged(done?logged.filter(x=>x!==id):[...logged,id])}><i>{done&&<Icon name="check" size={11}/>}</i>{done?'Logged':'Mark as eaten'}</button></article>})}<button className="add-meal"><Icon name="plus" size={15}/>Add Meal</button></div>
    </div>)}</section>
    <section className="card month-preview"><div><h2>Monthly Adherence Preview</h2><p>November 2026</p></div><div className="calendar-mini">{['M','T','W','T','F','S','S'].map((x,i)=><b key={i}>{x}</b>)}{Array.from({length:35},(_,i)=><span className={i<2?'empty':i%11===0?'bad':i%7===0?'warn':'good'} key={i}>{i>1?i-1:''}<i/></span>)}</div><div className="legend"><span><i className="good"/>On target</span><span><i className="warn"/>Near limit</span><span><i className="bad"/>Over limit</span></div></section>
  </div>
}

const historyRows = [
  ['Nov 26, 12:35 PM','Lunch','Grilled Chicken (180g), White Rice (150g), Broccoli (100g)','DB Match','P 62g · C 49g · F 7g','527'],
  ['Nov 26, 8:10 AM','Breakfast','Rolled Oats (60g), Boiled Eggs (2), Blueberries','DB Match','P 24g · C 52g · F 14g','420'],
  ['Nov 25, 7:20 PM','Dinner','Beef Pho Bowl (520g), Bean Sprouts, Herbs','AI Fallback','P 34g · C 66g · F 18g','610'],
  ['Nov 25, 1:05 PM','Lunch','Salmon Poke (420g), Brown Rice, Avocado','DB Match','P 39g · C 72g · F 22g','680'],
  ['Nov 24, 6:55 PM','Dinner','Tofu Vegetable Curry (480g), Jasmine Rice','AI Fallback','P 26g · C 78g · F 19g','590'],
]

function History() {
  const [modal,setModal]=useState(true)
  const [rows,setRows]=useState(historyRows)
  return <div>
    <PageHeader title="Meal History" subtitle="Review, edit, or export your nutrition records"><Button variant="outline" icon="download">Export CSV</Button></PageHeader>
    <section className="card filter-bar"><div className="search-input"><Icon name="search" size={17}/><input placeholder="Search by food name (e.g., Pho, Chicken)…"/></div><label><span>From</span><div>2026-11-20 <Icon name="calendar" size={15}/></div></label><label><span>To</span><div>2026-11-26 <Icon name="calendar" size={15}/></div></label><div className="filter-select">All Meal Types <span>⌄</span></div><div className="filter-select">All Sources <span>⌄</span></div><button className="reset">Reset</button></section>
    <section className="card table-card"><div className="table-meta"><strong>23 meal records</strong><span>Nov 20 – Nov 26, 2026</span></div><div className="history-table"><div className="tr th"><span>Meal</span><span>Food Items</span><span>Nutrition Source</span><span>Macros</span><span>Calories</span><span/></div>
      {rows.map((r,i)=><div className="tr" key={r[0]+r[1]}><div className="meal-cell"><img src="/nutrivision-meal.png"/><div><strong>{r[0]}</strong><Badge tone={i%3===0?'blue':'slate'}>{r[1]}</Badge></div></div><span className="foods">{r[2]}</span><div><Badge tone={r[3]==='DB Match'?'green':'amber'}>{r[3]}</Badge></div><span>{r[4]}</span><b>{r[5]} <small>kcal</small></b><div className="row-actions"><button><Icon name="eye" size={17}/></button><button className="delete" onClick={()=>setModal(true)}><Icon name="trash" size={17}/></button></div></div>)}
    </div><div className="pagination"><span>Showing 1–5 of 23</span><div><button>‹</button><button className="active">1</button><button>2</button><button>3</button><button>›</button></div></div></section>
    {modal&&<div className="modal-wrap"><button className="modal-scrim" aria-label="Close" onClick={()=>setModal(false)}/><div className="modal"><div className="danger-icon"><Icon name="trash" size={22}/></div><h2>Delete Meal Record?</h2><p>This will permanently remove <strong>Lunch (527 kcal)</strong> and recalculate your daily progress. This action cannot be undone.</p><div><Button variant="outline" onClick={()=>setModal(false)}>Cancel</Button><Button variant="danger" icon="trash" onClick={()=>{setRows(rows.slice(1));setModal(false)}}>Delete Meal</Button></div></div></div>}
  </div>
}

const benchmark = [
  ['REF-01','Steamed White Rice','150','195','201','6','3.1%'],
  ['REF-02','Boiled Eggs (2 pcs)','100','155','162','7','4.5%'],
  ['REF-03','Beef Pho Bowl','520','610','654','44','7.2%'],
  ['REF-04','Grilled Chicken Breast','180','297','319','22','7.4%'],
  ['REF-05','Avocado Toast','210','385','428','43','11.2%'],
]

function Evaluation() {
  const [tab,setTab]=useState('Reference Evaluation')
  return <div>
    <PageHeader title="Accuracy Evaluation & Profile"><div className="top-tabs">{['Reference Evaluation','Profile & Calorie Goals'].map(x=><button className={tab===x?'active':''} onClick={()=>setTab(x)} key={x}>{x}</button>)}</div></PageHeader>
    <div className="eval-kpis"><section className="card"><div className="eval-icon blue"><Icon name="check"/></div><div><span>Test Cases Evaluated</span><strong>10 <small>/ 10</small></strong></div></section><section className="card"><div className="eval-icon green"><Icon name="sparkles"/></div><div><span>Mean Absolute Error (MAE)</span><strong className="green-text">28.4 <small>kcal</small></strong></div></section><section className="card"><div className="eval-icon purple"><Icon name="grid"/></div><div><span>Mean Percentage Error</span><strong>6.2%</strong><Badge>Within acceptable margin (&lt;10%)</Badge></div></section></div>
    <section className="card benchmark"><div className="card-head"><div><h2>Estimated vs. Reference Calorie Benchmark</h2><p>Validated against USDA FoodData Central and nutrition labels</p></div><Button icon="sparkles">Run All Benchmarks</Button></div><div className="benchmark-table"><div className="br th"><span>Case ID & Meal Name</span><span>Portion</span><span>Ground Truth</span><span>Software Est.</span><span>Abs. Error</span><span>Error</span></div>{benchmark.map(r=><div className="br" key={r[0]}><div><b>{r[0]}</b><span>{r[1]}</span></div><span>{r[2]} g</span><span>{r[3]} kcal<small>USDA / Label</small></span><b>{r[4]} kcal</b><span>{r[5]} kcal</span><Badge tone={Number(r[6].replace('%',''))>=10?'amber':'green'}>{r[6]}</Badge></div>)}</div>
      <div className="info-callout"><Icon name="info" size={20}/><p><strong>Documented Limitations:</strong> Calorie estimates depend on visual portion estimation accuracy; hidden cooking oils, sauces, and occluded ingredients may introduce a ±10–15% variance.</p></div>
    </section>
    <section className="profile-card card"><div className="profile-title"><div className="eval-icon green"><Icon name="user"/></div><div><h2>Profile & TDEE Targets</h2><p>Personalized calorie goals based on your body profile</p></div><button className="text-btn">Edit profile</button></div><div className="profile-fields">{[['Gender','Male'],['Age','21 years'],['Height','172 cm'],['Weight','71 kg'],['Activity Level','Moderate'],['Goal','Lose Weight']].map(x=><div key={x[0]}><span>{x[0]}</span><b>{x[1]}</b></div>)}</div><div className="target-output"><div><small>Basal Metabolic Rate</small><b>1,685 <span>kcal</span></b></div><i/><div><small>Total Daily Energy</small><b>2,612 <span>kcal</span></b></div><i/><div className="daily-target"><small>Recommended Daily Target</small><b>2,212 <span>kcal / day</span></b></div></div></section>
  </div>
}

export default function App() {
  const [screen, setScreen] = useState<Screen>('dashboard')
  return <div className="app-shell"><Sidebar active={screen} setActive={setScreen}/><main className="main"><div className="content">
    {screen==='dashboard'&&<Dashboard goScan={()=>setScreen('scan')}/>}
    {screen==='scan'&&<ScanMeal/>}
    {screen==='planner'&&<Planner/>}
    {screen==='history'&&<History/>}
    {screen==='profile'&&<Evaluation/>}
  </div></main></div>
}
