'use strict';
const $ = (id) => document.getElementById(id);
const fmt = (value, digits=0) => value == null ? '—' : new Intl.NumberFormat('vi-VN',{maximumFractionDigits:digits,minimumFractionDigits:digits}).format(value);
const esc = (v) => String(v ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const date = (v) => v ? new Intl.DateTimeFormat('vi-VN',{day:'2-digit',month:'2-digit',year:'numeric',timeZone:'UTC'}).format(new Date(v.length===10?v+'T00:00:00Z':v)) : '—';
const shortDate = (v) => new Intl.DateTimeFormat('vi-VN',{day:'2-digit',month:'2-digit',timeZone:'UTC'}).format(new Date(v+'T00:00:00Z'));
const charts = new Map();
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
const state = {products:[],inventory:[],alerts:[],forecast:null,metrics:null,dashboard:null,productPage:1,inventoryPage:1,movementPage:1,movementSku:null};
const mobileLayout = () => matchMedia('(max-width: 800px)').matches;
let forecastSelectionRequest = 0;

async function api(path, options={}) {
  const headers = {'Accept':'application/json', ...options.headers};
  if(options.body){headers['Content-Type']='application/json';headers['X-CSRF-Token']=document.querySelector('meta[name="csrf-token"]').content;}
  const response = await fetch('/api'+path,{...options,headers});
  const result = await response.json().catch(()=>({ok:false,error:{message:'Phản hồi từ server không hợp lệ.'}}));
  if(!response.ok || !result.ok) {const error=new Error(result.error?.message||'Không thể hoàn tất yêu cầu.');error.status=response.status;throw error;}
  return result.data;
}
function toast(message, error=false){
  const el=document.createElement('div');el.className='toast '+(error?'error-toast':'');el.setAttribute('role',error?'alert':'status');
  el.innerHTML=`<div class="d-flex"><div class="toast-body">${esc(message)}</div><button class="btn-close me-3 m-auto" data-bs-dismiss="toast" aria-label="Đóng"></button></div>`;
  $('toast-region').append(el);const instance=new bootstrap.Toast(el,{delay:error?9000:5000});instance.show();el.addEventListener('hidden.bs.toast',()=>el.remove());
}
function bind(id,event,fn){$(id)?.addEventListener(event,async(e)=>{try{await fn(e);}catch(error){toast(error.message,true);}});}
async function busy(button,task,label='Đang xử lý…'){
  const original=button.innerHTML;button.disabled=true;button.innerHTML=`<span class="btn-spinner" aria-hidden="true"></span>${esc(label)}`;button.setAttribute('aria-busy','true');
  try{return await task();}finally{button.disabled=false;button.innerHTML=original;button.removeAttribute('aria-busy');}
}
function counter(id,value,digits=0){
  const el=$(id);if(!el)return;
  const key='retailiq-kpi:'+document.body.dataset.page+':'+id;
  let previous=el.dataset.number;
  try{previous=previous??sessionStorage.getItem(key);}catch(e){}
  const next=value==null?'null':String(value);
  el.textContent=fmt(value,digits);el.dataset.number=next;
  if(!reducedMotion&&previous!=null&&previous!==next){
    const span=document.createElement('span');span.className='kpi-change';span.textContent=fmt(value,digits);el.replaceChildren(span);
  }
  try{sessionStorage.setItem(key,next);}catch(e){}
}
function palette(){const s=getComputedStyle(document.documentElement);return Object.fromEntries(['cyan','blue','violet','amber','muted','text','border-soft','surface','bg'].map(k=>[k,s.getPropertyValue('--'+k).trim()]));}
function chart(id,type,data,options={}){
  const c=palette();Chart.defaults.color=c.muted;Chart.defaults.font.family="'Segoe UI', sans-serif";Chart.defaults.font.size=11;
  const scales={x:{grid:{display:false},border:{display:false},ticks:{color:c.muted,maxRotation:0,autoSkip:true,maxTicksLimit:7,font:{size:11}}},y:{grid:{color:c['border-soft'],drawTicks:false},border:{display:false},ticks:{color:c.muted,padding:10,maxTicksLimit:5,font:{size:11}},beginAtZero:true}};
  const legend={display:false,labels:{color:c.muted,usePointStyle:true,boxWidth:7,padding:18,font:{size:11}}};
  const tooltip={backgroundColor:c.surface,titleColor:c.text,bodyColor:c.text,borderColor:c['border-soft'],borderWidth:1,padding:14,cornerRadius:9,displayColors:true,titleFont:{size:12,weight:'600'},bodyFont:{size:12},bodySpacing:6,callbacks:{
    title:items=>{const item=items[0],dates=item?.chart.data.sourceDates;return dates?date(dates[item.dataIndex]):item?.label||'';},
    label:ctx=>`${ctx.dataset.label}: ${fmt(ctx.chart.options.indexAxis==='y'?ctx.parsed.x:ctx.parsed.y,2)}`
  }};
  const plugins={...options.plugins,legend:{...legend,...options.plugins?.legend,labels:{...legend.labels,...options.plugins?.legend?.labels,font:{size:11}}},tooltip:{...tooltip,...options.plugins?.tooltip,callbacks:{...tooltip.callbacks,...options.plugins?.tooltip?.callbacks}}};
  const mergedScales=Object.fromEntries(Object.entries(scales).map(([axis,base])=>[axis,{...base,...options.scales?.[axis],ticks:{...base.ticks,...options.scales?.[axis]?.ticks},grid:{...base.grid,...options.scales?.[axis]?.grid}}]));
  const resolved={responsive:true,maintainAspectRatio:false,animation:reducedMotion?false:{duration:260},interaction:{intersect:false,mode:'index'},...options,plugins,scales:mergedScales};
  let instance=charts.get(id);
  if(instance&&instance.config.type===type){instance.data=data;instance.options=resolved;instance.update(reducedMotion?'none':undefined);}
  else{instance?.destroy();instance=new Chart($(id),{type,data,options:resolved});charts.set(id,instance);}
  return instance;
}
function lineData(rows,label='Lượng bán ghi nhận',key='quantity'){
  const c=palette();return {sourceDates:rows.map(r=>r.date),labels:rows.map(r=>shortDate(r.date)),datasets:[{label,data:rows.map(r=>r[key]),borderColor:c.cyan,backgroundColor:context=>{const area=context.chart.chartArea;if(!area)return 'transparent';const g=context.chart.ctx.createLinearGradient(0,area.top,0,area.bottom);g.addColorStop(0,document.documentElement.dataset.bsTheme==='light'?'#087f7214':'#57ddc618');g.addColorStop(1,'transparent');return g;},fill:true,borderWidth:2.2,pointRadius:0,pointHoverRadius:5,tension:.22}]};
}
function productCell(p,i=0){return `<div class="product-cell"><span class="product-swatch swatch-${i%4}">${esc(p.sku.slice(0,2))}</span><div><span class="product-name" title="${esc(p.name||'Chưa có tên từ nguồn')}">${esc(p.name||'Chưa có tên từ nguồn')}</span><span class="product-code">${esc(p.sku)}</span>${p.is_simulated?'<span class="badge-soft violet mt-1">Dữ liệu mô phỏng</span>':''}</div></div>`;}
const labels={healthy:['Đủ hàng','cyan'],low:['Sắp hết','amber'],out:['Hết hàng','red'],uninitialized:['Chưa nhập tồn','neutral'],missing:['Thiếu dữ liệu','neutral'],critical:['Khẩn cấp','red'],high:['Cao','amber'],medium:['Theo dõi','violet']};
function badge(status){const [label,color]=labels[status]||[status,'neutral'];return `<span class="badge-soft ${color}">${esc(label)}</span>`;}
function csv(name,rows){if(!rows.length){toast('Chưa có dữ liệu để xuất.',true);return;}const keys=Object.keys(rows[0]);const cell=v=>{let s=String(v??'');if(/^[=+\-@\t\r]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"';};const body='\uFEFF'+[keys,...rows.map(r=>keys.map(k=>r[k]))].map(r=>r.map(cell).join(',')).join('\r\n');const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([body],{type:'text/csv;charset=utf-8;'}));a.download=name+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);toast('Đã xuất dữ liệu CSV.');}
function connectionState(target,message){$(target).innerHTML=`<div class="connection-state"><svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"/></svg><div><h3>Cần kết nối MySQL để tiếp tục</h3><p>${esc(message)} Tạo database và tài khoản, điền .env, chạy init-db và seed-data theo README. Tồn kho sẽ chưa có số dư cho đến khi bạn tự nhập.</p><button class="btn btn-secondary btn-sm" data-bs-toggle="modal" data-bs-target="#help-modal">Xem các bước cấu hình</button></div></div>`;}
function tableError(id,columns,message){$(id).innerHTML=`<tr><td class="loading-cell" colspan="${columns}">${esc(message)}</td></tr>`;}
async function catalog(){if(!state.products.length)state.products=(await api('/products?per_page=50')).items;return state.products;}
async function withTableLoading(id,task){
  const wrap=$(id)?.closest('.table-responsive');
  if(wrap){wrap.dataset.pending=String(Number(wrap.dataset.pending||0)+1);wrap.setAttribute('aria-busy','true');wrap.classList.add('table-loading');}
  try{return await task();}finally{if(wrap){wrap.dataset.pending=String(Math.max(0,Number(wrap.dataset.pending)-1));if(wrap.dataset.pending==='0'){wrap.classList.remove('table-loading');wrap.setAttribute('aria-busy','false');}}}
}
function enhanceTables(){
  document.querySelectorAll('.table-responsive').forEach((wrap,i)=>{
    const label=wrap.closest('.panel')?.querySelector('h2')?.textContent||'Bảng dữ liệu';
    wrap.tabIndex=0;wrap.setAttribute('role','region');wrap.setAttribute('aria-label',label+' — có thể cuộn ngang');
    const hint=document.createElement('div');hint.className='table-scroll-hint';hint.id='table-hint-'+i;
    hint.innerHTML='<span aria-hidden="true">↔</span><span>Vuốt để xem đủ cột · bàn phím: chọn bảng và dùng phím mũi tên.</span>';
    wrap.before(hint);wrap.setAttribute('aria-describedby',hint.id);
  });
}

async function initShell(){
  function syncSidebar(){
    const mobile=mobileLayout(),open=mobile&&document.documentElement.classList.contains('sidebar-open');
    if(!mobile)document.documentElement.classList.remove('sidebar-open');
    $('sidebar').inert=mobile&&!open;document.querySelector('.app-shell').inert=open;
    $('sidebar-toggle').setAttribute('aria-expanded',String(mobile?open:!document.documentElement.classList.contains('sidebar-collapsed')));
    if(open){$('sidebar').setAttribute('role','dialog');$('sidebar').setAttribute('aria-modal','true');}
    else{$('sidebar').removeAttribute('role');$('sidebar').removeAttribute('aria-modal');}
  }
  function closeSidebar(restore=true){document.documentElement.classList.remove('sidebar-open');syncSidebar();if(restore)$('sidebar-toggle').focus();}
  bind('sidebar-toggle','click',()=>{
    if(mobileLayout()){document.documentElement.classList.toggle('sidebar-open');syncSidebar();if(document.documentElement.classList.contains('sidebar-open'))$('sidebar-close').focus();}
    else{document.documentElement.classList.add('sidebar-transitioning');const collapsed=document.documentElement.classList.toggle('sidebar-collapsed');try{localStorage.setItem('retailiq-sidebar',collapsed?'collapsed':'expanded');}catch(e){}syncSidebar();setTimeout(()=>document.documentElement.classList.remove('sidebar-transitioning'),260);}
  });
  bind('sidebar-close','click',()=>closeSidebar());bind('sidebar-backdrop','click',()=>closeSidebar());
  addEventListener('resize',syncSidebar);syncSidebar();
  bind('theme-toggle','click',async()=>{const theme=document.documentElement.dataset.bsTheme==='dark'?'light':'dark';document.documentElement.dataset.bsTheme=theme;try{localStorage.setItem('retailiq-theme',theme);}catch(e){}await repaintCharts();});
  bind('notifications-toggle','click',()=>{const panel=$('notifications-panel');panel.hidden=!panel.hidden;$('notifications-toggle').setAttribute('aria-expanded',String(!panel.hidden));});
  document.addEventListener('click',e=>{if(!e.target.closest('.notification-wrap')){$('notifications-panel').hidden=true;$('notifications-toggle').setAttribute('aria-expanded','false');}});
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'){
      if(!$('notifications-panel').hidden){$('notifications-panel').hidden=true;$('notifications-toggle').setAttribute('aria-expanded','false');$('notifications-toggle').focus();}
      if(document.documentElement.classList.contains('sidebar-open')){e.preventDefault();closeSidebar();}
    }
    if(e.key==='Tab'&&mobileLayout()&&document.documentElement.classList.contains('sidebar-open')){
      const focusable=Array.from($('sidebar').querySelectorAll('a[href],button:not([disabled])')).filter(el=>el.getClientRects().length);
      const first=focusable[0],last=focusable.at(-1);
      if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}
      else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}
    }
  });
  const modalFocus=new WeakMap();
  document.querySelectorAll('.modal').forEach(modal=>{
    modal.addEventListener('show.bs.modal',()=>{modalFocus.set(modal,state.nextModalTrigger||document.activeElement);state.nextModalTrigger=null;if(document.documentElement.classList.contains('sidebar-open'))closeSidebar(false);});
    modal.addEventListener('shown.bs.modal',()=>modal.querySelector('input:not([type="hidden"]):not([readonly]):not([disabled]),select:not([disabled]),textarea,button.btn-close')?.focus());
    modal.addEventListener('hidden.bs.modal',()=>{
      if(mobileLayout()&&document.documentElement.classList.contains('sidebar-open'))closeSidebar();
      let target=modalFocus.get(modal);
      if(target&&!target.isConnected){
        for(const key of ['stock','settings','ledger','productDetail','replenish']){
          if(target.dataset[key]){const attribute='data-'+key.replace(/[A-Z]/g,c=>'-'+c.toLowerCase());target=Array.from(document.querySelectorAll('['+attribute+']')).find(el=>el.dataset[key]===target.dataset[key])||target;break;}
        }
      }
      if(target?.isConnected&&!target.disabled&&!target.closest('[inert]'))target.focus();else ($('inventory-search')||$('product-search')||$('sidebar-toggle')).focus();
    });
  });
  try{const h=await api('/health');$('notification-status').textContent=h.database.ready?'MySQL đã kết nối. Dữ liệu lịch sử kết thúc '+date(h.data_last_day)+'.':h.database.reason;}catch(e){$('notification-status').textContent=e.message;}
}
async function repaintCharts(){const page=document.body.dataset.page;if(page==='dashboard'&&state.dashboard){renderSales(state.dashboard.trend);renderRanking(state.dashboard.top_products);}if(page==='analytics'&&state.metrics)renderMetricCharts();if(page==='forecast'&&state.forecast)await renderForecastChart(state.forecast);if(page==='products'&&state.detailRows)chart('product-detail-chart','line',lineData(state.detailRows));}

function renderSales(rows){chart('sales-chart','line',lineData(rows));$('sales-skeleton').hidden=true;$('trend-period').textContent=shortDate(rows[0].date)+' – '+date(rows.at(-1).date);}
function renderRanking(products){const c=palette();chart('ranking-chart','bar',{labels:products.map(p=>p.sku),datasets:[{label:'Tổng lượng bán',data:products.map(p=>p.total_units),backgroundColor:[c.cyan,c.blue,c.violet,c.amber,c.muted],borderRadius:4,barThickness:13}]},{indexAxis:'y',interaction:{intersect:false,mode:'nearest'},scales:{x:{grid:{color:c['border-soft']},border:{display:false},ticks:{maxTicksLimit:4,callback:v=>v>=1000?fmt(v/1000)+'k':v}},y:{grid:{display:false},border:{display:false},ticks:{color:c.muted,padding:9}}},plugins:{legend:{display:false},tooltip:{callbacks:{title:items=>products[items[0].dataIndex].name||items[0].label,label:ctx=>fmt(ctx.parsed.x)+' đơn vị'}}}});}
async function initDashboard(){
  const d=await api('/dashboard');state.dashboard=d;counter('sku-count',d.sku_count);counter('total-units',d.total_units);counter('alert-count',d.stock_alert_count);counter('forecast-total',d.forecast_7_total,1);
  $('dashboard-coverage').innerHTML=`<div class="coverage-note"><span aria-hidden="true">◉</span><div><strong>${d.database.ready?fmt(d.sku_count-d.inventory_initialized)+' SKU chưa nhập tồn kho':'Tồn kho chưa đủ dữ liệu'}</strong><br>${d.database.ready?'Các SKU chưa có số dư chưa thể đánh giá là an toàn hay hết hàng.':'Kết nối MySQL và nhập số dư để bắt đầu theo dõi.'} <a href="/inventory">Kiểm tra kho ↗</a></div></div><div class="coverage-note"><span aria-hidden="true">◇</span><div><strong>Độ phủ dự báo: ${d.forecast_coverage}/${d.sku_count} SKU</strong><br>${d.forecast_coverage===d.sku_count?'Đã đủ dự báo cho tổng 7 ngày, trong Historical Forecast Demo.':'KPI tổng sẽ có khi đủ dự báo cho toàn bộ danh mục.'} <a href="/forecast">Mở AI Forecast ↗</a></div></div>`;
  $('history-period').textContent=date(d.start)+' – '+date(d.end);$('forecast-total-sub').textContent=d.forecast_coverage===50?'DemandCast v3 · 03–09/12/2011 · đủ 50 SKU':`Chưa đủ dự báo · ${d.forecast_coverage}/50 SKU`;
  $('alert-count-sub').textContent=d.database.ready?`Đã nhập tồn cho ${d.inventory_initialized}/50 SKU${d.inventory_simulated?' · '+d.inventory_simulated+' mô phỏng':''}`:'Chưa có kết nối MySQL';
  const acc=d.accuracy_ladder||{},inv=d.inventory_impact||{};
  if($('exec-store-acc'))$('exec-store-acc').textContent=fmt(acc.total_store_pct,2)+'%';
  if($('exec-catalog-counts'))$('exec-catalog-counts').textContent=`${fmt(d.active_catalog_sku_count)} / ${fmt(d.class_a_sku_count)}`;
  if($('exec-fill-rate'))$('exec-fill-rate').textContent=`${fmt(inv.ml_fill_rate_pct,2)}% / ${fmt(inv.group_a_fill_rate_pct,2)}%`;
  if($('exec-post-peak-inv'))$('exec-post-peak-inv').textContent=inv.post_peak_end_inv_gbp!=null?`£${fmt(inv.post_peak_end_inv_gbp/1000,1)}K`:'—';
  renderSales(d.trend);renderRanking(d.top_products);
  $('top-products-body').innerHTML=d.top_products.map((p,i)=>`<tr><td>${productCell(p,i)}</td><td class="text-end number-cell">${fmt(p.total_units)}</td><td class="text-end number-cell muted">${fmt(p.average_daily,1)}</td><td><a class="table-action" href="/products?q=${encodeURIComponent(p.sku)}" aria-label="Chi tiết ${esc(p.sku)}">↗</a></td></tr>`).join('');
  $('insights-list').innerHTML=d.insights.map((s,i)=>`<div class="insight-item"><span class="insight-index">0${i+1}</span><p>${esc(s)}</p></div>`).join('');
  const stock=$('stock-overview-content');if(!d.database.ready){stock.innerHTML='<span class="badge-soft amber">MYSQL CHƯA CẤU HÌNH</span><p class="mt-3">Chưa có dữ liệu tồn kho. Kết nối MySQL và nhập số dư để hiển thị cảnh báo.</p>';}else if(!d.inventory_initialized){stock.textContent='Chưa có số dư ban đầu. Nhập tồn kho để bắt đầu đánh giá từng SKU.';}else if(!d.stock_alerts.length){stock.textContent=`Không có cảnh báo trong ${d.inventory_initialized} SKU đã nhập số dư. ${d.sku_count-d.inventory_initialized} SKU còn thiếu dữ liệu tồn kho; chưa thể kết luận tình trạng của các SKU này.`;}else{stock.innerHTML=d.stock_alerts.map(p=>`<div class="stock-alert-row">${productCell(p)}<span>${fmt(p.quantity)} đơn vị</span>${badge(p.status)}<a href="/inventory?sku=${encodeURIComponent(p.sku)}" class="text-link">Xem kho ↗</a></div>`).join('');}
  let trendRequest=0;
  document.querySelectorAll('[data-trend-days]').forEach(button=>{
    button.setAttribute('aria-pressed',String(button.classList.contains('active')));
    button.addEventListener('click',()=>busy(button,async()=>{const sequence=++trendRequest;const wrap=$('sales-chart').closest('.chart-wrap');wrap.setAttribute('aria-busy','true');try{const rows=await api('/sales?days='+button.dataset.trendDays);if(sequence!==trendRequest)return;state.dashboard.trend=rows;renderSales(rows);document.querySelectorAll('[data-trend-days]').forEach(b=>{b.classList.toggle('active',b===button);b.setAttribute('aria-pressed',String(b===button));});}finally{if(sequence===trendRequest)wrap.setAttribute('aria-busy','false');}},'…').catch(e=>toast(e.message,true)));
  });
  bind('export-dashboard','click',()=>csv('retailiq-historical-sales',d.trend));
}

let productSearchTimer;
let productRequest=0;
async function loadProducts(){
  const sequence=++productRequest;const [sort,direction]=$('product-sort').value.split(':');
  const query=new URLSearchParams({q:$('product-search').value,activity:$('product-activity').value,sort,direction,page:state.productPage,per_page:10});
  const result=await withTableLoading('products-body',()=>api('/products?'+query));if(sequence!==productRequest)return;
  $('products-body').innerHTML=result.items.length?result.items.map((p,i)=>`<tr><td>${productCell(p,i)}</td><td><span class="badge-soft ${p.stability_tier==='AX'?'cyan':p.stability_tier==='AY'?'violet':'amber'}">${esc(p.stability_tier||p.abc_xyz_segment||'—')}</span>${p.weekly_cv!=null?`<div class="muted small mt-1">CV ${fmt(p.weekly_cv,2)} · Line ${esc(p.product_line||'—')}</div>`:''}</td><td class="text-end number-cell">${fmt(p.total_units)}</td><td class="text-end number-cell muted">${fmt(p.average_daily,1)}</td><td class="text-end number-cell">${fmt(p.rop_ml)} <span class="muted">/ ${fmt(p.safety_stock_ml)}</span></td><td><span class="badge-soft ${p.last_30_units?'cyan':'neutral'}">${p.last_30_units?'Có ghi nhận bán':'Không ghi nhận bán'}</span></td><td class="text-end"><button class="table-action" data-product-detail="${esc(p.sku)}">Chi tiết ↗</button></td></tr>`).join(''):'<tr><td colspan="7" class="loading-cell">Không tìm thấy sản phẩm phù hợp. Thử mã SKU hoặc từ khóa khác.</td></tr>';
  $('product-count').textContent=result.total?`${(result.page-1)*10+1}–${Math.min(result.page*10,result.total)} trong ${result.total} sản phẩm`:'0 sản phẩm';$('product-page').textContent=`${result.page} / ${Math.max(1,Math.ceil(result.total/10))}`;$('product-prev').disabled=result.page===1;$('product-next').disabled=result.page*10>=result.total;
}
async function openProduct(sku,trigger){
  const [p,rows]=await Promise.all([api('/products/'+encodeURIComponent(sku)),api('/products/'+encodeURIComponent(sku)+'/sales?days=90')]);
  $('detail-sku').textContent=`SKU ${p.sku} · Line ${p.product_line||'—'} · ${p.stability_tier||p.abc_xyz_segment||'—'}`;$('product-modal-title').textContent=p.name||p.sku;
  $('product-detail-stats').innerHTML=[['Tổng lượng bán lịch sử',fmt(p.total_units)],['TB đơn vị / ngày',fmt(p.average_daily,1)],['Phân nhóm NB11 (CV)',`${p.stability_tier||p.abc_xyz_segment||'—'}${p.weekly_cv!=null?' ('+fmt(p.weekly_cv,2)+')':''}`],['ROP ML / An toàn (NB13)',`${fmt(p.rop_ml)} / ${fmt(p.safety_stock_ml)}`]].map(([label,v])=>`<div class="detail-stat"><span>${label}</span><strong>${v}</strong></div>`).join('');
  $('detail-inventory').href='/inventory?sku='+encodeURIComponent(sku);$('detail-forecast').href='/forecast?sku='+encodeURIComponent(sku);state.detailRows=rows;
  const modal=bootstrap.Modal.getOrCreateInstance($('product-modal'));$('product-modal').addEventListener('shown.bs.modal',()=>chart('product-detail-chart','line',lineData(rows)),{once:true});state.nextModalTrigger=trigger;modal.show();
}
async function initProducts(){
  $('product-search').value=new URLSearchParams(location.search).get('q')||'';
  bind('product-search','input',()=>{clearTimeout(productSearchTimer);productSearchTimer=setTimeout(()=>{state.productPage=1;loadProducts().catch(e=>toast(e.message,true));},220);});
  ['product-activity','product-sort'].forEach(id=>bind(id,'change',()=>{state.productPage=1;return loadProducts();}));
  bind('product-prev','click',()=>{state.productPage--;return loadProducts();});bind('product-next','click',()=>{state.productPage++;return loadProducts();});
  bind('products-body','click',e=>{const button=e.target.closest('[data-product-detail]');if(button)return busy(button,()=>openProduct(button.dataset.productDetail,button),'…');});
  bind('export-products','click',async()=>csv('retailiq-50-real-products',await catalog()));await loadProducts();
}

async function renderForecastChart(f){
  const rows=await api('/products/'+encodeURIComponent(f.sku)+'/sales?days=14&before='+encodeURIComponent(f.origin));const all=[...rows.map(r=>r.date),...f.days.map(r=>r.date)];const c=palette();
  if(state.forecast?.sku!==f.sku)return;
  chart('forecast-chart','line',{sourceDates:all,labels:all.map(shortDate),datasets:[{label:'Lượng bán ghi nhận',data:[...rows.map(r=>r.quantity),...f.days.map(()=>null)],borderColor:c.cyan,pointRadius:2,pointHoverRadius:5,borderWidth:2.2,tension:.22},{label:'Dự báo v3_Direct_7D_Raw',data:[...rows.slice(0,-1).map(()=>null),rows.at(-1).quantity,...f.days.map(r=>r.quantity)],borderColor:c.violet,backgroundColor:'#a084ee0c',pointRadius:3,pointHoverRadius:6,borderDash:[5,4],borderWidth:2.2,tension:.22,fill:true}]},{plugins:{legend:{display:true,position:'bottom'}}});
}
function forecastFeedback(message,error=false){
  const el=$('forecast-feedback');el.classList.toggle('is-error',error);el.setAttribute('role',error?'alert':'status');
  el.innerHTML=`<span class="status-dot" aria-hidden="true"></span><span>${esc(message)}</span>`;
}
function pickerLabel(){
  const p=state.products.find(p=>p.sku===$('forecast-sku').value);if(!p)return;
  $('sku-picker-selection').innerHTML=`<strong>${esc(p.sku)}</strong><small title="${esc(p.name||p.sku)}">${esc(p.name||'Chưa có tên từ nguồn')}</small>`;
  $('sku-picker-toggle').setAttribute('aria-label','Chọn sản phẩm: '+p.sku+' — '+(p.name||''));
}
function initSkuPicker(){
  const picker=$('sku-picker'),toggle=$('sku-picker-toggle'),popup=$('sku-picker-popup'),search=$('sku-picker-search'),list=$('sku-picker-options');
  let items=[],active=0;
  picker.classList.add('sku-enhanced');toggle.hidden=false;$('forecast-sku').hidden=true;$('forecast-sku').tabIndex=-1;$('forecast-sku').setAttribute('aria-hidden','true');
  function highlight(){
    list.querySelectorAll('[role="option"]').forEach((el,i)=>el.classList.toggle('is-active',i===active));
    const option=list.querySelector('[data-picker-index="'+active+'"]');
    if(option){search.setAttribute('aria-activedescendant',option.id);option.scrollIntoView({block:'nearest'});}
    else search.removeAttribute('aria-activedescendant');
  }
  function render(){
    const query=search.value.trim().toLocaleLowerCase('vi');items=state.products.filter(p=>(p.sku+' '+(p.name||'')).toLocaleLowerCase('vi').includes(query));active=0;
    $('sku-picker-count').textContent=items.length+' / '+state.products.length+' sản phẩm';
    list.innerHTML=items.length?items.map((p,i)=>`<button type="button" role="option" tabindex="-1" id="sku-option-${i}" data-picker-index="${i}" aria-selected="${p.sku===$('forecast-sku').value}" aria-label="${esc(p.sku+' — '+(p.name||''))}" class="sku-option"><div><strong>${esc(p.sku)}</strong><span>${esc(p.name||'Chưa có tên từ nguồn')}</span></div>${p.sku===$('forecast-sku').value?'<em aria-hidden="true">✓</em>':''}</button>`).join(''):'<p class="field-hint p-2">Không có SKU phù hợp. Thử mã hoặc tên khác.</p>';
    highlight();
  }
  function close(focus=false){popup.hidden=true;toggle.setAttribute('aria-expanded','false');search.setAttribute('aria-expanded','false');if(focus)toggle.focus();}
  function open(){if(toggle.disabled)return;popup.hidden=false;toggle.setAttribute('aria-expanded','true');search.setAttribute('aria-expanded','true');search.value='';render();const rect=toggle.getBoundingClientRect();popup.classList.toggle('opens-above',innerHeight-rect.bottom<360&&rect.top>360);search.focus();}
  function choose(index){const p=items[index];if(!p)return;$('forecast-sku').value=p.sku;pickerLabel();close(true);$('forecast-sku').dispatchEvent(new Event('change',{bubbles:true}));}
  bind('sku-picker-toggle','click',()=>popup.hidden?open():close(true));bind('sku-picker-search','input',render);
  bind('sku-picker-options','click',e=>{const option=e.target.closest('[data-picker-index]');if(option)choose(Number(option.dataset.pickerIndex));});
  toggle.addEventListener('keydown',e=>{if(e.key==='ArrowDown'){e.preventDefault();open();}});
  search.addEventListener('keydown',e=>{
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();active=items.length?(active+(e.key==='ArrowDown'?1:-1)+items.length)%items.length:0;highlight();}
    if(e.key==='Enter'){e.preventDefault();choose(active);}
    if(e.key==='Escape'){e.preventDefault();e.stopPropagation();close(true);}
  });
  picker.addEventListener('focusout',()=>requestAnimationFrame(()=>{if(!picker.contains(document.activeElement))close();}));
  document.addEventListener('click',e=>{if(!picker.contains(e.target))close();});
  state.closePicker=close;state.openPicker=open;pickerLabel();
}
async function displayForecast(f){
  state.forecast=f;$('forecast-sku').value=f.sku;pickerLabel();$('forecast-empty').hidden=true;counter('forecast-sum',f.total,2);$('forecast-storage').textContent=f.persisted?'Đã lưu MySQL':'Lưu tạm server';
  $('forecast-storage-note').textContent=(f.persisted?'Lần chạy #'+f.run_id:'Mất khi khởi động lại')+(f.rop_ml!=null?` · ROP ML: ${fmt(f.rop_ml,0)} · SS: ${fmt(f.safety_stock_ml,0)}`:'');
  if($('forecast-actual-compare'))$('forecast-actual-compare').textContent=f.target_raw!=null?`Thực tế 7D (target_raw): ${fmt(f.target_raw,0)} đv · Nhóm ${f.stability_tier||f.abc_xyz_segment||'—'}`:'Đơn vị · suy luận trực tiếp v3_direct_7d_best.json';
  const extra=[f.stability_tier?'Ổn định '+f.stability_tier:f.abc_xyz_segment?'Nhóm '+f.abc_xyz_segment:null,f.target_raw!=null?'Thực tế 7D: '+fmt(f.target_raw,0):null,f.rop_ml!=null?'ROP ML: '+fmt(f.rop_ml,0):null].filter(Boolean).join(' · ');
  $('forecast-chart-subtitle').textContent=`${f.sku} · ${f.name||''}${extra?' · '+extra:''}`;$('forecast-table-subtitle').textContent=`${f.sku} · ${date(f.origin)} – ${date(f.end)} · ${f.model} (48 Gold features)`;$('export-forecast').disabled=false;
  $('forecast-body').innerHTML=f.days.map(d=>`<tr><td>${date(d.date)}</td><td class="muted">${new Intl.DateTimeFormat('vi-VN',{weekday:'long',timeZone:'UTC'}).format(new Date(d.date+'T00:00:00Z'))}</td><td><span class="badge-soft neutral">Horizon ${d.horizon}</span></td><td class="text-end number-cell">${fmt(d.quantity,4)}</td><td class="text-end number-cell muted">${fmt(Math.ceil(d.quantity))}</td></tr>`).join('');await renderForecastChart(f);
  forecastFeedback(`Đã suy luận 7 ngày từ v3_direct_7d_best.json cho ${f.sku} · ${date(f.origin)} – ${date(f.end)}${f.target_raw!=null?' (Thực tế 7D: '+fmt(f.target_raw,0)+' đơn vị)':''}. ${f.persisted?'Kết quả lưu trong MySQL.':'Kết quả hiện chỉ lưu tạm trên server.'}`);
  if(!reducedMotion){$('forecast-output').classList.remove('output-reveal');requestAnimationFrame(()=>$('forecast-output').classList.add('output-reveal'));}
}
async function executeForecast(all=false){
  const selected=$('forecast-sku').value;if(!selected)throw new Error('Hãy chọn một SKU trước khi dự báo.');
  const originEl=$('forecast-origin');
  const originValue=originEl.value||originEl.dataset.origin||'2011-12-03';
  originEl.dataset.origin=originValue;
  ++forecastSelectionRequest;state.closePicker?.();
  const buttons=[$('run-forecast'),$('run-all-forecasts'),$('sku-picker-toggle'),$('forecast-sku'),originEl];buttons.forEach(b=>b.disabled=true);
  $('forecast-output').setAttribute('aria-busy','true');$('forecast-loading').hidden=false;forecastFeedback(all?'Đang chạy mô hình v3_direct_7d_best.json cho toàn bộ 50 SKU. Vui lòng chờ kết quả.':'Đang suy luận 48 đặc trưng Gold cho '+selected+'…');
  try{const result=await api('/forecasts',{method:'POST',body:JSON.stringify({skus:all?(await catalog()).map(p=>p.sku):[selected],origin:originValue})});await displayForecast(result.results.find(f=>f.sku===selected)||result.results[0]);toast(all?'Đã dự báo 7 ngày cho đủ 50 SKU.':'Đã chạy dự báo 7 ngày từ v3_direct_7d_best.json.');if(result.notice)toast(result.notice);}
  catch(error){forecastFeedback(error.message,true);throw error;}
  finally{buttons.forEach(b=>b.disabled=false);$('forecast-output').setAttribute('aria-busy','false');$('forecast-loading').hidden=true;}
}
async function loadSelectedForecast(){
  const sequence=++forecastSelectionRequest,sku=$('forecast-sku').value;pickerLabel();
  forecastFeedback('Đang kiểm tra kết quả đã lưu cho '+sku+'…');
  try{
    const latest=await api('/forecasts/latest?sku='+encodeURIComponent(sku));if(sequence!==forecastSelectionRequest)return;
    if(latest){await displayForecast(latest);}
    else{state.forecast=null;charts.get('forecast-chart')?.destroy();charts.delete('forecast-chart');$('forecast-empty').hidden=false;counter('forecast-sum',null);$('forecast-storage').textContent='Chưa chạy';$('forecast-storage-note').textContent='Kết quả sẽ lưu vào MySQL khi sẵn sàng';$('forecast-table-subtitle').textContent='Chưa có dự báo cho SKU '+sku;tableError('forecast-body',5,'Chọn Dự báo 7 ngày để chạy suy luận v3_direct_7d_best.json cho SKU '+sku+'.');$('export-forecast').disabled=true;forecastFeedback('Đã chọn '+sku+'. Nhấn Dự báo 7 ngày để chạy mô hình.');}
  }catch(error){if(sequence===forecastSelectionRequest)forecastFeedback(error.message,true);throw error;}
}
async function initForecast(){
  const [products,health]=await Promise.all([catalog(),api('/health')]);
  $('forecast-sku').innerHTML=products.map(p=>`<option value="${esc(p.sku)}">${esc(p.sku)} — ${esc(p.name||'Chưa có tên')}</option>`).join('');
  if(health.valid_origins?.length){
    const originEl=$('forecast-origin');
    const latestOrigin=health.forecast_origin||health.valid_origins.at(-1);
    originEl.innerHTML=[...health.valid_origins].reverse().map(o=>{
      const endDate=new Date(o+'T00:00:00Z');endDate.setUTCDate(endDate.getUTCDate()+6);
      const endIso=endDate.toISOString().slice(0,10);
      return `<option value="${esc(o)}"${o===latestOrigin?' selected':''}>${date(o)} – ${date(endIso)}${o===latestOrigin?' (Mặc định)':''}</option>`;
    }).join('');
    originEl.dataset.origin=latestOrigin;
    bind('forecast-origin','change',()=>{originEl.dataset.origin=originEl.value;});
  }
  const sku=new URLSearchParams(location.search).get('sku');if(products.some(p=>p.sku===sku))$('forecast-sku').value=sku;
  initSkuPicker();$('run-forecast').disabled=false;$('run-all-forecasts').disabled=false;
  bind('forecast-form','submit',e=>{e.preventDefault();return busy($('run-forecast'),()=>executeForecast(false),'Đang dự báo…');});
  bind('run-all-forecasts','click',()=>busy($('run-all-forecasts'),()=>executeForecast(true),'Đang chạy 50 SKU…'));
  bind('forecast-sku','change',loadSelectedForecast);bind('forecast-empty-select','click',()=>state.openPicker());
  bind('export-forecast','click',()=>{if(state.forecast)csv('retailiq-historical-forecast-'+state.forecast.sku,state.forecast.days.map(d=>({sku:state.forecast.sku,...d,historical_demo:true,model:state.forecast.model})));});
  await loadSelectedForecast();
}

function renderInventory(){
  const q=$('inventory-search').value.toLowerCase().trim(),filter=$('inventory-filter').value;
  const items=state.inventory.filter(p=>(p.sku+' '+(p.name||'')).toLowerCase().includes(q)&&(filter==='all'||p.status===filter));
  const pages=Math.max(1,Math.ceil(items.length/10));state.inventoryPage=Math.min(state.inventoryPage,pages);
  const start=(state.inventoryPage-1)*10,visible=items.slice(start,start+10);
  $('inventory-body').innerHTML=visible.length?visible.map((p,i)=>`<tr><td>${productCell(p,i)}</td><td class="text-end number-cell">${fmt(p.quantity)}</td><td class="text-end number-cell muted">${fmt(p.threshold)} / ${fmt(p.safety_stock)}</td><td>${badge(p.status)}</td><td class="text-end"><div class="d-flex justify-content-end gap-1"><button class="table-action" data-stock="${esc(p.sku)}" aria-label="${p.quantity==null?'Nhập tồn ban đầu':'Giao dịch kho'} SKU ${esc(p.sku)}">${p.quantity==null?'Nhập tồn':'Giao dịch'} ↗</button><button class="table-action" data-settings="${esc(p.sku)}" aria-label="Thiết lập cảnh báo SKU ${esc(p.sku)}">Thiết lập</button><button class="table-action" data-ledger="${esc(p.sku)}" aria-label="Lịch sử kho SKU ${esc(p.sku)}">Lịch sử</button></div></td></tr>`).join(''):'<tr><td colspan="5" class="loading-cell">Không có sản phẩm phù hợp bộ lọc. Thử tìm kiếm hoặc chọn trạng thái khác.</td></tr>';
  $('inventory-count').textContent=items.length?`${start+1}–${Math.min(start+10,items.length)} / ${items.length} SKU phù hợp`:'0 SKU phù hợp';
  $('inventory-page').textContent=`${state.inventoryPage} / ${pages}`;$('inventory-prev').disabled=state.inventoryPage<=1;$('inventory-next').disabled=state.inventoryPage>=pages;
}
async function loadMovements(){
  const params=new URLSearchParams({page:state.movementPage,per_page:10});if(state.movementSku)params.set('sku',state.movementSku);
  const result=await withTableLoading('movements-body',()=>api('/stock-movements?'+params));const kinds={initial:'Tồn ban đầu',receipt:'Nhập hàng',issue:'Xuất hàng',adjustment:'Điều chỉnh'};
  $('movements-body').innerHTML=result.items.length?result.items.map(m=>`<tr><td class="muted">${esc(new Date(m.created_at).toLocaleString('vi-VN'))}</td><td>${esc(m.sku)}</td><td>${kinds[m.kind]||esc(m.kind)}</td><td class="text-end number-cell ${m.delta<0?'text-danger':''}">${m.delta>0?'+':''}${fmt(m.delta)}</td><td class="text-end number-cell">${fmt(m.balance_after)}</td><td class="muted">${esc(m.note)}</td></tr>`).join(''):'<tr><td colspan="6" class="loading-cell">Chưa có giao dịch kho.</td></tr>';
  $('movement-count').textContent=`${result.total} giao dịch${state.movementSku?' · SKU '+state.movementSku:''} · trang ${state.movementPage}`;$('movement-prev').disabled=state.movementPage===1;$('movement-next').disabled=state.movementPage*10>=result.total;$('clear-movement-filter').hidden=!state.movementSku;
}
async function loadInventory(){
  try{state.inventory=await withTableLoading('inventory-body',()=>api('/inventory'));const simulated=state.inventory.filter(p=>p.is_simulated).length;$('inventory-connection').innerHTML=simulated?`<div class="notice historical-notice"><div><strong>Dữ liệu mô phỏng · ${simulated} SKU</strong><p>Các số dư có nhãn mô phỏng dùng để kiểm thử/demo. Tổng tồn kho và cảnh báo trên trang bao gồm các SKU này; không phải tồn kho thực tế đã xác minh.</p></div></div>`:'';counter('inv-initialized',state.inventory.filter(p=>p.quantity!=null).length);counter('inv-total',state.inventory.reduce((s,p)=>s+(p.quantity||0),0));counter('inv-alerts',state.inventory.filter(p=>['low','out'].includes(p.status)).length);renderInventory();await loadMovements();}
  catch(e){if(e.status===503){connectionState('inventory-connection',e.message);tableError('inventory-body',5,'Chưa có dữ liệu tồn kho từ MySQL.');['inv-initialized','inv-total','inv-alerts'].forEach(id=>$(id).textContent='—');}else throw e;}
}
function openStock(sku,suggestion=null){
  const p=[...state.inventory,...state.alerts].find(p=>p.sku===sku);if(!p)return;
  state.stockSku=sku;state.stockRequestId=null;state.stockSignature=null;$('stock-form').reset();$('stock-error').hidden=true;$('stock-modal-product').textContent=`${p.sku} · ${p.name||''} · Tồn hiện tại: ${fmt(p.quantity)}${p.is_simulated?' · Dữ liệu mô phỏng':''}`;
  const select=$('stock-kind');for(const option of select.options)option.disabled=p.quantity==null?option.value!=='initial':option.value==='initial';select.value=p.quantity==null?'initial':'receipt';$('stock-quantity').value=suggestion==null?'':suggestion;$('stock-note').value=suggestion==null?'':`Nhập hàng theo DemandCast v3_Direct_7D_Raw & Seasonal Asymmetric ML ROP (03–09/12/2011); SKU ${sku}`;stockKindChanged();state.nextModalTrigger=document.activeElement;bootstrap.Modal.getOrCreateInstance($('stock-modal')).show();
}
function stockKindChanged(){
  const kind=$('stock-kind').value;$('stock-quantity').min=['receipt','issue'].includes(kind)?'1':'0';$('stock-quantity-label').textContent=kind==='adjustment'?'Số dư mới sau điều chỉnh (đơn vị)':'Số lượng (đơn vị)';$('stock-simulation-wrap').hidden=kind!=='initial';
  const copy={initial:['Nhập tồn kho ban đầu','Ghi nhận số dư đầu tiên. Nếu dùng cho demo, hãy chọn nhãn dữ liệu mô phỏng.'],receipt:['Nhập hàng vào kho','Số lượng nhập sẽ cộng vào số dư hiện tại. Giao dịch cần thao tác xác nhận.'],issue:['Xuất hàng khỏi kho','Backend kiểm tra số lượng và từ chối khi lượng xuất vượt số dư.'],adjustment:['Điều chỉnh số dư tồn kho','Nhập số dư mới sau điều chỉnh, không nhập số chênh lệch. Ghi rõ lý do để lưu nhật ký.']};
  $('stock-modal-title').textContent=copy[kind][0];$('stock-quantity-hint').textContent=copy[kind][1];
}
function bindStockForm(after){
  bind('stock-kind','change',stockKindChanged);
  bind('stock-form','submit',async e=>{e.preventDefault();$('stock-error').hidden=true;
    const payload={kind:$('stock-kind').value,quantity:Number($('stock-quantity').value),note:$('stock-note').value.trim(),is_simulated:$('stock-kind').value==='initial'&&$('stock-simulated').checked};const signature=JSON.stringify(payload);
    if(state.stockSignature!==signature){state.stockRequestId=crypto.randomUUID();state.stockSignature=signature;}payload.request_id=state.stockRequestId;
    await busy($('confirm-stock'),async()=>{try{await api('/inventory/'+encodeURIComponent(state.stockSku)+'/movements',{method:'POST',body:JSON.stringify(payload)});bootstrap.Modal.getInstance($('stock-modal')).hide();toast('Đã ghi giao dịch và cập nhật số dư MySQL.');await after();}catch(err){$('stock-error').textContent=err.message;$('stock-error').hidden=false;$('stock-error').tabIndex=-1;$('stock-error').focus();}},'Đang ghi nhận…');
  });
}
async function loadInventoryPolicyTables(){
  try{
    const data=await api('/inventory-policy');const s=data.summary||{};
    if($('nb13-fill-all'))$('nb13-fill-all').textContent=fmt(s.ml_fill_rate_pct,2)+'%';
    if($('nb13-fill-a'))$('nb13-fill-a').textContent=fmt(s.group_a_fill_rate_pct,2)+'%';
    if($('nb13-drop-a'))$('nb13-drop-a').textContent='-'+fmt(s.group_a_stockout_reduction_vs_ml_pct,1)+'%';
    if($('nb13-post-peak'))$('nb13-post-peak').textContent='£'+fmt((s.post_peak_end_inv_gbp||0)/1000,1)+'K';
    if($('nb13-overall-body'))$('nb13-overall-body').innerHTML=(data.overall_comparison||[]).map(r=>`<tr class="${r.policy==='Seasonal Asymmetric ML ROP'?'selected-row':''}"><td>${esc(r.scope)}</td><td><strong>${esc(r.policy)}</strong>${r.policy==='Seasonal Asymmetric ML ROP'?' <span class="badge-soft cyan">CHAMPION</span>':''}</td><td class="text-end number-cell">${fmt(r.n_skus)}</td><td class="text-end number-cell">${fmt(r.fill_rate_pct,2)}%</td><td class="text-end number-cell">${fmt(r.csl_achieved_pct,2)}%</td><td class="text-end number-cell">£${fmt(r.stockout_lost_revenue_gbp,0)}</td><td class="text-end number-cell">£${fmt(r.post_peak_ending_inventory_value_gbp,0)}</td><td class="text-end number-cell">${fmt(r.mid_cycle_topups_triggered)}</td></tr>`).join('');
    if($('nb13-abcxyz-body'))$('nb13-abcxyz-body').innerHTML=(data.policy||[]).map(r=>`<tr class="${r.abc_xyz_segment==='ALL_ACTIVE'?'selected-row':''}"><td><strong>${esc(r.abc_xyz_segment)}</strong></td><td class="text-end number-cell">${fmt(r.n_skus)}</td><td class="text-end number-cell">${fmt(r.seasonal_target_sl_pct,1)}%</td><td class="text-end number-cell muted">${fmt(r.naive_fill_rate_pct,2)}%</td><td class="text-end number-cell muted">${fmt(r.ml_fill_rate_pct,2)}%</td><td class="text-end number-cell"><strong>${fmt(r.seasonal_fill_rate_pct,2)}%</strong></td><td class="text-end number-cell">£${fmt(r.seasonal_lost_revenue_gbp,0)}</td><td class="text-end number-cell">£${fmt(r.seasonal_lost_rev_saved_vs_naive_gbp,0)}</td></tr>`).join('');
    if($('rop-top50-body'))$('rop-top50-body').innerHTML=(data.rop_top50||[]).map((r,i)=>`<tr><td><div class="product-cell"><span class="product-swatch swatch-${i%4}">${esc(String(r.stock_code).slice(0,2))}</span><div><span class="product-name">${esc(r.clean_description||r.stock_code)}</span><span class="product-code">${esc(r.stock_code)} · Line ${esc(r.product_line||'—')}</span></div></div></td><td><span class="badge-soft ${String(r.abc_xyz_7d).startsWith('A')?'cyan':'violet'}">${esc(r.abc_xyz_7d)}</span></td><td class="text-end number-cell">${fmt(r.avg_pred_7d_v3_raw,1)}</td><td class="text-end number-cell">${fmt(r.avg_ss_seasonal,0)}</td><td class="text-end number-cell"><strong>${fmt(r.latest_cycle4_rop_seasonal,0)}</strong></td><td class="text-end number-cell muted">${fmt(r.rop_naive_static,0)}</td><td class="text-end number-cell">${fmt(r.seasonal_fill_rate_pct,1)}% <span class="muted">/ ${fmt(r.naive_fill_rate_pct,1)}%</span></td></tr>`).join('');
  }catch(e){toast('Không đọc được báo cáo NB13: '+e.message,true);}
}
async function initInventory(){
  $('inventory-search').value=new URLSearchParams(location.search).get('sku')||'';
  bind('inventory-search','input',()=>{state.inventoryPage=1;renderInventory();});bind('inventory-filter','change',()=>{state.inventoryPage=1;renderInventory();});bind('refresh-inventory','click',()=>busy($('refresh-inventory'),loadInventory));
  bind('inventory-prev','click',()=>{state.inventoryPage--;renderInventory();});bind('inventory-next','click',()=>{state.inventoryPage++;renderInventory();});
  bind('inventory-body','click',async e=>{const stock=e.target.closest('[data-stock]'),settings=e.target.closest('[data-settings]'),ledger=e.target.closest('[data-ledger]');if(stock)openStock(stock.dataset.stock);if(settings){const p=state.inventory.find(p=>p.sku===settings.dataset.settings);state.settingSku=p.sku;$('settings-product').textContent=p.sku+' · '+(p.name||'');$('setting-threshold').value=p.threshold;$('setting-safety').value=p.safety_stock;$('settings-error').hidden=true;bootstrap.Modal.getOrCreateInstance($('settings-modal')).show();}if(ledger){state.movementSku=ledger.dataset.ledger;state.movementPage=1;await loadMovements();$('movements-body').scrollIntoView({behavior:reducedMotion?'instant':'smooth',block:'center'});}});
  bind('settings-form','submit',async e=>{e.preventDefault();await busy(e.submitter,async()=>{try{await api('/inventory/'+encodeURIComponent(state.settingSku)+'/settings',{method:'PUT',body:JSON.stringify({threshold:Number($('setting-threshold').value),safety_stock:Number($('setting-safety').value)})});bootstrap.Modal.getInstance($('settings-modal')).hide();toast('Đã lưu ngưỡng cảnh báo và tồn kho an toàn.');await loadInventory();}catch(err){$('settings-error').textContent=err.message;$('settings-error').hidden=false;}});});
  bindStockForm(loadInventory);bind('movement-prev','click',()=>{state.movementPage--;return loadMovements();});bind('movement-next','click',()=>{state.movementPage++;return loadMovements();});bind('clear-movement-filter','click',()=>{state.movementSku=null;state.movementPage=1;return loadMovements();});bind('export-inventory','click',()=>csv('retailiq-user-managed-inventory',state.inventory));
  await Promise.all([loadInventoryPolicyTables(),loadInventory()]);
}

function alertReason(p){
  if(p.quantity==null&&p.forecast_7_days==null)return 'Chưa có số dư và dự báo hợp lệ. Cần bổ sung cả hai nguồn dữ liệu.';
  if(p.quantity==null)return 'Chưa nhập số dư tồn kho. Không thể đánh giá thiếu hàng từ dự báo riêng lẻ.';
  if(p.forecast_7_days==null)return 'Chưa có dự báo 7 ngày hợp lệ cho SKU này.';
  if(p.priority==='critical')return 'Số dư bằng 0; kế hoạch dự báo và tồn kho an toàn cần bổ sung hàng.';
  if(p.priority==='high')return `Tồn ${fmt(p.quantity)} thấp hơn dự báo ${fmt(p.forecast_7_days,2)} đơn vị trong 7 ngày.`;
  if(p.priority==='medium')return 'Cần bổ sung để đáp ứng mức dự báo cộng tồn kho an toàn.';
  return 'Số dư đáp ứng dự báo và tồn kho an toàn trong mô phỏng này.';
}
function renderAlerts(){
  const filter=$('alert-filter').value;const items=state.alerts.filter(p=>filter==='all'||p.priority===filter);
  $('alerts-body').innerHTML=items.length?items.map((p,i)=>`<tr><td>${productCell(p,i)}</td><td class="text-end number-cell">${fmt(p.quantity)}</td><td class="text-end number-cell">${fmt(p.forecast_7_days,2)}</td><td class="text-end number-cell muted">${fmt(p.safety_stock)}</td><td class="text-end number-cell">${fmt(p.suggested_order)}</td><td>${badge(p.priority)}<details class="alert-reason"><summary>Vì sao?</summary><p>${esc(alertReason(p))}</p></details></td><td>${p.suggested_order>0?`<button class="btn btn-secondary btn-sm" data-replenish="${esc(p.sku)}">Xem & nhập kho ↗</button>`:p.priority==='missing'?`<a class="text-link" href="${p.quantity==null?'/inventory?sku=':'/forecast?sku='}${encodeURIComponent(p.sku)}">Bổ sung dữ liệu ↗</a>`:'<span class="muted">Chưa cần bổ sung</span>'}</td></tr>`).join(''):'<tr><td colspan="7" class="loading-cell">Không có SKU ở mức ưu tiên đã chọn. Bạn có thể chọn bộ lọc khác.</td></tr>';
}
async function loadAlerts(){try{const result=await withTableLoading('alerts-body',()=>api('/replenishments'));state.alerts=result.items;$('alerts-connection').innerHTML='';counter('repl-count',result.items.filter(p=>p.suggested_order>0).length);counter('repl-total',result.items.reduce((s,p)=>s+(p.suggested_order||0),0));counter('repl-missing',result.items.filter(p=>p.priority==='missing').length);renderAlerts();}catch(e){if(e.status===503){connectionState('alerts-connection',e.message);tableError('alerts-body',7,'Cần tồn kho từ MySQL và dự báo hợp lệ trước khi tính đề xuất.');}else throw e;}}
async function initAlerts(){bind('refresh-alerts','click',()=>busy($('refresh-alerts'),loadAlerts));bind('alert-filter','change',renderAlerts);bind('alerts-body','click',e=>{const b=e.target.closest('[data-replenish]');if(b){const p=state.alerts.find(p=>p.sku===b.dataset.replenish);openStock(p.sku,p.suggested_order);}});bindStockForm(loadAlerts);await Promise.all([loadInventoryPolicyTables(),loadAlerts()]);}

function renderComparison(){
  const metric=$('comparison-metric').value,c=palette(),rows=state.metrics.comparison,label=metric==='WAPE_percent'?'WAPE':metric;
  $('comparison-metric-description').textContent=label+(metric==='WAPE_percent'?' · phần trăm sai số':' · đơn vị bán ghi nhận')+' · thấp hơn tốt hơn';
  $('comparison-chart').setAttribute('aria-label',label+' Validation và Test của 4 mô hình');
  chart('comparison-chart','bar',{labels:rows.map(r=>r.Model),datasets:[{label:label+' Validation',data:rows.map(r=>r[metric+'_Validation']),backgroundColor:c.cyan,borderRadius:5,maxBarThickness:30},{label:label+' Test',data:rows.map(r=>r[metric+'_Test']),backgroundColor:c.violet,borderRadius:5,maxBarThickness:30}]},{plugins:{legend:{display:true,position:'bottom'},tooltip:{callbacks:{label:ctx=>ctx.dataset.label+': '+fmt(ctx.parsed.y,4)+(metric==='WAPE_percent'?'%':'')}}}});
}
function renderMetricCharts(){
  renderComparison();const m=state.metrics,c=palette(),colors=[c.cyan,c.violet,c.blue,c.amber];
  const models=[...new Set(m.horizons.filter(r=>r.Dataset==='test').map(r=>r.Model))];
  chart('horizon-chart','line',{labels:[1,2,3,4,5,6,7].map(h=>'H'+h),datasets:models.map((model,i)=>({label:model,data:m.horizons.filter(r=>r.Dataset==='test'&&r.Model===model).sort((a,b)=>a.Horizon-b.Horizon).map(r=>r.MAE),borderColor:colors[i%colors.length],backgroundColor:colors[i%colors.length],pointRadius:3,borderWidth:i===0?2.5:1.6,tension:.22}))},{plugins:{legend:{display:true,position:'bottom'}}});
}
function renderModelDetails(){
  $('model-details').innerHTML=state.metrics.comparison.map(row=>`<details><summary><span>${esc(row.Model)}</span>${row.ChosenByValidation?' <span class="badge-soft cyan">Đã chọn</span>':''}</summary><dl class="metric-detail-grid">${[
    ['MAE Validation',fmt(row.MAE_Validation,2)],['MAE Test',fmt(row.MAE_Test,2)],
    ['RMSE Validation',fmt(row.RMSE_Validation,2)],['RMSE Test',fmt(row.RMSE_Test,2)],
    ['WAPE Validation',fmt(row.WAPE_percent_Validation,2)+'%'],['WAPE Test',fmt(row.WAPE_percent_Test,2)+'%'],
    ['Top 50 Acc (Test)',fmt(row.Top50_Accuracy_Test,2)+'%'],['Total Store Acc',fmt(row.TotalStore_Accuracy_Test,2)+'%']
  ].map(([key,value])=>`<div><dt>${key}</dt><dd>${value}</dd></div>`).join('')}</dl></details>`).join('');
}
function renderSensitivity(){const items=state.metrics.sensitivity.filter(r=>r.Model===$('sensitivity-model').value);$('sensitivity-body').innerHTML=items.map(r=>`<tr><td>${esc(r.Scope)}</td><td class="text-end number-cell">${fmt(r.CalendarDays)}</td><td class="text-end number-cell">${fmt(r.N)}</td><td class="text-end number-cell">${fmt(r.MAE,2)}</td><td class="text-end number-cell">${fmt(r.RMSE,2)}</td><td class="text-end number-cell">${r.WAPE_percent==null?'—':fmt(r.WAPE_percent,2)+'% / '+fmt(r.Accuracy_percent,2)+'%'}</td><td class="text-end number-cell muted">${fmt(r.RelativeBias_percent,2)}%</td></tr>`).join('');}
function renderNb09(){
  const slice=$('nb09-slice')?.value;const rows=(state.metrics.ablation_global_v4||[]).filter(r=>!slice||r.slice===slice);
  if($('nb09-body'))$('nb09-body').innerHTML=rows.map(r=>`<tr class="${String(r.model_name).includes('v3_Direct_7D_Raw')?'selected-row':''}"><td><strong>${esc(r.model_name)}</strong></td><td class="text-end number-cell">${fmt(r.cum_7d_wape_pct,2)}%</td><td class="text-end number-cell">${fmt(r.cum_7d_acc_pct,2)}%</td><td class="text-end number-cell">${fmt(r.cum_7d_mae,2)}</td><td class="text-end number-cell">${fmt(r.cum_7d_rmse,2)}</td><td class="text-end number-cell muted">${fmt(r.cum_7d_rel_bias_pct,2)}%</td></tr>`).join('');
}
function renderNb10(){
  const slice=$('nb10-slice')?.value;const rows=(state.metrics.calibration_v4||[]).filter(r=>!slice||r.slice===slice);
  if($('nb10-body'))$('nb10-body').innerHTML=rows.map(r=>`<tr class="${String(r.model_name).includes('Champion')?'selected-row':''}"><td><strong>${esc(r.model_name)}</strong></td><td class="text-end number-cell">${fmt(r.cum_7d_wape_pct,2)}%</td><td class="text-end number-cell">${fmt(r.cum_7d_acc_pct,2)}%</td><td class="text-end number-cell">${fmt(r.cum_7d_rmse,2)}</td><td class="text-end number-cell muted">${fmt(r.cum_7d_bias_units,2)}</td><td class="text-end number-cell muted">${fmt(r.cum_7d_rel_bias_pct,2)}%</td></tr>`).join('');
}
function renderNb12(){
  const slice=$('nb12-slice')?.value;
  const rows=(state.metrics.exogenous_ablation||[]).filter(r=>r.model_family==='v3_Direct_7D'&&(!slice||r.slice===slice));
  if($('nb12-ablation-body'))$('nb12-ablation-body').innerHTML=rows.map(r=>`<tr class="${String(r.config).includes('Baseline')?'selected-row':''}"><td><strong>${esc(r.config)}</strong></td><td class="text-end number-cell">${fmt(r.n_exog_features)}</td><td class="text-end number-cell">${fmt(r.cum_7d_wape_pct,2)}%</td><td class="text-end number-cell">${fmt(r.cum_7d_acc_pct,2)}%</td><td class="text-end number-cell ${r.delta_wape_vs_base_pp<=0?'verdict-improve':'verdict-degrade'}">${r.delta_wape_vs_base_pp>0?'+':''}${fmt(r.delta_wape_vs_base_pp,2)} pp</td><td class="text-end number-cell muted">${fmt(r.relative_bias_pct,2)}%</td></tr>`).join('');
  const drops=(state.metrics.exogenous_drop_one||[]).filter(r=>r.model_family==='v3_Direct_7D'&&(!slice||r.slice===slice));
  if($('nb12-drop-body'))$('nb12-drop-body').innerHTML=drops.map(r=>`<tr><td><strong>${esc(r.exog_group)}</strong></td><td>${esc(r.slice)}</td><td class="text-end number-cell">${fmt(r.wape_all_pct,2)}%</td><td class="text-end number-cell">${fmt(r.wape_without_group_pct,2)}%</td><td class="text-end number-cell ${r.marginal_delta_wape_pp<=0?'verdict-improve':'verdict-degrade'}">${r.marginal_delta_wape_pp>0?'+':''}${fmt(r.marginal_delta_wape_pp,2)} pp</td><td><span class="badge-soft ${r.verdict_slice==='IMPROVES'?'cyan':'amber'}">${esc(r.verdict_slice)}</span></td></tr>`).join('');
}
async function initAnalytics(){state.metrics=await api('/model-metrics');const acc=state.metrics.metadata?.accuracy_ladder||{};const inv=state.metrics.inventory_summary||{};
  $('metric-val').textContent=fmt(acc.total_store_pct,2)+'%';$('metric-test').textContent=fmt(acc.product_line_pct,2)+'%';$('metric-rmse').textContent=fmt(acc.top50_pct,2)+'%';$('metric-wape').textContent=fmt(inv.ml_fill_rate_pct,2)+'%';
  $('metrics-body').innerHTML=state.metrics.comparison.map(r=>`<tr class="${r.ChosenByValidation?'selected-row':''}"><td><strong>${esc(r.Model)}</strong>${r.ChosenByValidation?' <span class="badge-soft cyan">SELECTED</span>':''}</td>${['MAE_Validation','RMSE_Validation','WAPE_percent_Validation','MAE_Test','RMSE_Test','WAPE_percent_Test'].map(key=>`<td class="text-end number-cell">${fmt(r[key],2)}${key.startsWith('WAPE')?'%':''}</td>`).join('')}<td class="text-end number-cell"><strong>${fmt(r.TotalStore_Accuracy_Test,2)}%</strong></td></tr>`).join('');
  if($('abc-xyz-body'))$('abc-xyz-body').innerHTML=(state.metrics.abc_xyz||[]).map(r=>`<tr><td><strong>${esc(r.segment)}</strong></td><td class="text-end number-cell">${fmt(r.n_skus)}</td><td class="text-end number-cell">${fmt(r.volume_share_pct,2)}%</td><td class="text-end number-cell"><strong>${fmt(r.accuracy_7d_pct,2)}%</strong></td><td class="text-end number-cell">${fmt(r.wape_pct,2)}%</td><td class="text-end number-cell">${fmt(r.mae,2)}</td><td class="text-end number-cell muted">${fmt(r.relative_bias_pct,2)}%</td><td class="text-end number-cell ${r.delta_raw_minus_capped_acc_pp>=0?'verdict-improve':'verdict-degrade'}">${r.delta_raw_minus_capped_acc_pp>=0?'+':''}${fmt(r.delta_raw_minus_capped_acc_pp,2)} pp</td></tr>`).join('');
  const nb09Slices=[...new Set((state.metrics.ablation_global_v4||[]).map(r=>r.slice))];
  if($('nb09-slice')){$('nb09-slice').innerHTML=nb09Slices.map(s=>`<option value="${esc(s)}">${esc(s)}</option>`).join('');bind('nb09-slice','change',renderNb09);}
  const nb10Slices=[...new Set((state.metrics.calibration_v4||[]).map(r=>r.slice))];
  if($('nb10-slice')){$('nb10-slice').innerHTML=nb10Slices.map(s=>`<option value="${esc(s)}">${esc(s)}</option>`).join('');bind('nb10-slice','change',renderNb10);}
  const stab=state.metrics.top50_stability_counts||{};
  if($('nb11-stability-strip'))$('nb11-stability-strip').innerHTML=`<span class="badge-soft cyan">AX (CV ≤ 0,50): ${fmt(stab.AX)} SKUs</span><span class="badge-soft violet">AY (0,50 &lt; CV ≤ 1,00): ${fmt(stab.AY)} SKUs</span><span class="badge-soft amber">AZ (CV &gt; 1,00): ${fmt(stab.AZ)} SKUs</span>`;
  if($('nb11-body'))$('nb11-body').innerHTML=(state.metrics.sku_frontier||[]).map(r=>`<tr class="${r.horizon_days===28&&String(r.granularity).includes('AX')?'selected-row':''}"><td>${esc(r.granularity)}</td><td class="text-end number-cell">${fmt(r.horizon_days)}D</td><td>${esc(r.method)}</td><td class="text-end number-cell">${fmt(r.n_skus)}</td><td class="text-end number-cell">${fmt(r.wape_pct,2)}%</td><td class="text-end number-cell"><strong>${fmt(r.accuracy_pct,2)}%</strong></td><td class="text-end number-cell muted">${fmt(r.relative_bias_pct,2)}%</td></tr>`).join('');
  const nb12Slices=[...new Set((state.metrics.exogenous_ablation||[]).map(r=>r.slice))];
  if($('nb12-slice')){$('nb12-slice').innerHTML=nb12Slices.map(s=>`<option value="${esc(s)}">${esc(s)}</option>`).join('');bind('nb12-slice','change',renderNb12);}
  renderMetricCharts();renderModelDetails();renderSensitivity();renderNb09();renderNb10();renderNb12();
  bind('comparison-metric','change',renderComparison);bind('sensitivity-model','change',renderSensitivity);bind('export-metrics','click',()=>csv('retailiq-demandcast-v3-comparison',state.metrics.comparison));
}

async function startApp(){
  if(document.body.dataset.uiInitialized==='true')return;
  document.body.dataset.uiInitialized='true';
  enhanceTables();
  initShell().catch(e=>toast(e.message,true));
  const handlers={dashboard:initDashboard,products:initProducts,forecast:initForecast,inventory:initInventory,alerts:initAlerts,analytics:initAnalytics};
  try{await handlers[document.body.dataset.page]?.();}catch(error){toast(error.message,true);const alert=document.createElement('div');alert.className='notice';alert.setAttribute('role','alert');alert.textContent='Không tải được dữ liệu: '+error.message;$('main-content').prepend(alert);document.querySelectorAll('.chart-skeleton').forEach(el=>el.hidden=true);document.querySelectorAll('.loading-cell').forEach(el=>el.textContent='Không tải được dữ liệu. Vui lòng tải lại trang.');}
  finally{$('main-content').setAttribute('aria-busy','false');document.body.dataset.uiReady='true';}
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',startApp,{once:true});else startApp();
