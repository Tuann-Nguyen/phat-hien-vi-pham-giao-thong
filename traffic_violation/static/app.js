const $=id=>document.getElementById(id);
let savedConfig = null;
const state={pilots:[],config:null,video:null,job:null,jobs:[],events:[],image:null,draw:null,points:[],pilotActive:false,pollErrors:0};
const escapeHTML=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function api(path,options={}){const r=await fetch(path,options);if(!r.ok){let d;try{d=await r.json()}catch{d={detail:r.statusText}}throw Error(typeof d.detail==='string'?d.detail:JSON.stringify(d.detail))}return r.json()}
function notify(message,error=false){$('message').hidden=false;$('message').textContent=message;$('message').style.background=error?'#fff0e8':'#edf4e2'}
function showPage(name){document.querySelectorAll('.page').forEach(p=>p.hidden=p.id!==name);document.querySelectorAll('.tab').forEach(b=>b.classList.toggle('active',b.dataset.page===name));if(name==='results')loadResults().catch(e=>notify(e.message,true))}
document.querySelectorAll('.tab').forEach(b=>b.onclick=()=>showPage(b.dataset.page));
function readConfig(){return JSON.parse($('config').value)}
function syncConfig(){
  const selectedZone=$('zone-select').value;
  const selectedSignal=$('signal-select').value;
  const zones=state.config.zones||[];
  const signals=state.config.signals||[];
  $('calibration-notice').textContent=state.config.detection_only?'Chỉ nhận diện/theo dõi: chưa áp dụng quy tắc vi phạm. Muốn phân tích vi phạm phải xác minh camera và bổ sung vùng, hướng, đèn phù hợp.':'Hiệu chỉnh vùng, hướng đường, vạch dừng và đèn đúng theo camera trước khi chạy.';
  document.querySelectorAll('[data-draw]').forEach(b=>b.disabled=!!state.config.detection_only);
  $('config').value=JSON.stringify(state.config,null,2);
  $('zone-select').innerHTML=zones.map(z=>`<option>${escapeHTML(z.id)}</option>`).join('');
  if(zones.some(z=>z.id===selectedZone))$('zone-select').value=selectedZone;
  $('signal-select').innerHTML=signals.map(s=>`<option>${escapeHTML(s.id)}</option>`).join('');
  if(signals.some(s=>s.id===selectedSignal))$('signal-select').value=selectedSignal;
  drawScene();
}
function drawSignalDetail(){
  const panel = $('signal-detail');
  const selected = (state.config?.signals||[]).find(s => s.id === $('signal-select').value);
  panel.hidden = true;
  if (!selected || !state.image || state.config.detection_only) return;
  const image = state.image;
  const [x1,y1,x2,y2] = selected.roi;
  if (![x1,y1,x2,y2].every(v => Number.isFinite(v) && v >= 0 && v <= 1)
      || x1 >= x2 || y1 >= y2) return;
  const x = Math.floor(x1 * image.width), y = Math.floor(y1 * image.height);
  const w = Math.max(1, Math.floor(x2 * image.width) - x);
  const h = Math.max(1, Math.floor(y2 * image.height) - y);
  const crop = $('signal-crop');
  const scale = Math.min(5, 240 / w, 160 / h);
  crop.width = Math.max(1, Math.round(w * scale));
  crop.height = Math.max(1, Math.round(h * scale));
  const ctx = crop.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(image, x,y,w,h, 0,0,crop.width,crop.height);
  const zones = (state.config.zones||[]).filter(z => z.signal_id === selected.id).map(z => z.id);
  const linked = zones.length ? zones.join(', ') : 'chưa gắn vùng đường';
  $('signal-caption').textContent = `Đèn ${selected.id} · ${w} × ${h} px · ${linked}`;
  panel.hidden = false;
}
$('signal-select').onchange = drawSignalDetail;

let previewVersion = 0;
function clearPreview(){
  previewVersion++;
  state.image = null;
  $('canvas-empty').hidden = false;
  drawScene();
  return previewVersion;
}
function loadPreview(url, version){
  const image = new Image();
  image.onload = () => {
    if (version !== previewVersion) return;
    state.image = image;
    $('scene').width = image.width;
    $('scene').height = image.height;
    $('canvas-empty').hidden = true;
    drawScene();
  };
  image.onerror = () => {
    if (version === previewVersion) notify('Không đọc được khung xem trước của video.', true);
  };
  image.src = url;
}
function drawScene(){drawSignalDetail();const c=$('scene'),ctx=c.getContext('2d');ctx.fillStyle='#1d2b27';ctx.fillRect(0,0,c.width,c.height);if(state.image)ctx.drawImage(state.image,0,0,c.width,c.height);const p=point=>[point[0]*c.width,point[1]*c.height];function line(points,color,close=false){if(!points?.length)return;ctx.strokeStyle=color;ctx.lineWidth=3;ctx.beginPath();points.forEach((pt,i)=>{const [x,y]=p(pt);i?ctx.lineTo(x,y):ctx.moveTo(x,y)});if(close)ctx.closePath();ctx.stroke()}
 if(state.config){for(const z of (state.config.zones||[])){line(z.polygon,'#a7d99d',true);line(z.stop_line,'#f9cd64');const x=z.polygon.reduce((s,p)=>s+p[0],0)/z.polygon.length,y=z.polygon.reduce((s,p)=>s+p[1],0)/z.polygon.length;const v=z.allowed_direction,n=Math.hypot(...v)||1;line([[x,y],[x+v[0]/n*.09,y+v[1]/n*.09]],'#72b9ff');ctx.fillStyle='#fff';ctx.font='14px system-ui';ctx.fillText(`${z.id} → ${z.signal_id||'không gắn đèn'}`,x*c.width,y*c.height-12)}for(const s of (state.config.signals||[])){const [a,b,d,e]=s.roi;line([[a,b],[d,b],[d,e],[a,e]],'#ff9d93',true);ctx.fillStyle='#fff';ctx.fillText(s.id,a*c.width,b*c.height-5)}}line(state.points,'#fff');for(const point of state.points){const [x,y]=p(point);ctx.beginPath();ctx.arc(x,y,4,0,Math.PI*2);ctx.fillStyle='#fff';ctx.fill()}}
document.querySelectorAll('[data-draw]').forEach(b=>b.onclick=()=>{try{state.config=readConfig();state.draw=b.dataset.draw;state.points=[];document.querySelectorAll('[data-draw]').forEach(x=>x.classList.toggle('active',x===b));$('draw-hint').textContent=state.draw==='polygon'?'Bấm các đỉnh của vùng, bấm đúp để kết thúc.':'Bấm hai điểm trên hình. Hướng: điểm đầu → điểm cuối.';drawScene()}catch(e){notify(e.message,true)}});
$('scene').onclick=e=>{if(!state.draw)return;const rect=e.target.getBoundingClientRect();state.points.push([+(Math.max(0,Math.min(1,(e.clientX-rect.left)/rect.width))).toFixed(5),+(Math.max(0,Math.min(1,(e.clientY-rect.top)/rect.height))).toFixed(5)]);if(state.draw!=='polygon'&&state.points.length===2)finishDraw();drawScene()};
$('scene').ondblclick=()=>{if(state.draw==='polygon'){if(state.points.length>1&&Math.hypot(state.points.at(-1)[0]-state.points.at(-2)[0],state.points.at(-1)[1]-state.points.at(-2)[1])<.01)state.points.pop();finishDraw()}};
function finishDraw(){
  const resetDraw = () => {
    state.draw = null;
    state.points = [];
    document.querySelectorAll('[data-draw]').forEach(b=>b.classList.remove('active'));
  };
  const points = state.points;
  const zones = state.config.zones || [];
  const signals = state.config.signals || [];
  if (state.draw === 'roi') {
    const s = signals.find(item => item.id === $('signal-select').value);
    if (!s) { notify('Chưa chọn hoặc chưa cấu hình đèn tín hiệu trong JSON.', true); resetDraw(); return; }
    const [x1,y1,x2,y2] = [Math.min(points[0][0],points[1][0]),Math.min(points[0][1],points[1][1]),Math.max(points[0][0],points[1][0]),Math.max(points[0][1],points[1][1])];
    if (x1 >= x2 || y1 >= y2) { notify('Vùng đèn tín hiệu phải có chiều rộng và chiều cao lớn hơn 0.', true); resetDraw(); return; }
    s.roi = [x1,y1,x2,y2];
  } else {
    if (!zones.length) { notify('Chế độ chỉ nhận diện: cần cấu hình vùng đường và tắt detection_only trong JSON trước khi vẽ.', true); resetDraw(); return; }
    const z = zones.find(item => item.id === $('zone-select').value);
    if (!z) { notify('Không tìm thấy vùng đường đang chọn.', true); resetDraw(); return; }
    if (state.draw === 'polygon') {
      if (points.length < 3) { notify('Vùng đường cần ít nhất 3 điểm.', true); resetDraw(); return; }
      z.polygon = points;
    } else if (state.draw === 'line') {
      if (points[0][0] === points[1][0] && points[0][1] === points[1][1]) { notify('Vạch dừng cần hai điểm khác nhau.', true); resetDraw(); return; }
      z.stop_line = points;
      z.signal_id = $('signal-select').value || null;
      z.crossing_direction = z.allowed_direction;
    } else if (state.draw === 'direction') {
      const dx = +(points[1][0]-points[0][0]).toFixed(5), dy = +(points[1][1]-points[0][1]).toFixed(5);
      if (dx === 0 && dy === 0) { notify('Hướng di chuyển cần hai điểm khác nhau.', true); resetDraw(); return; }
      z.allowed_direction = [dx, dy];
      z.crossing_direction = z.allowed_direction;
    } else return;
  }
  resetDraw();
  syncConfig();
}
$('apply-config').onclick=()=>{try{state.config=readConfig();syncConfig();notify('Đã cập nhật bản vẽ. Bấm Lưu cấu hình để kiểm tra tính hợp lệ.')}catch(e){notify(e.message,true)}};
$('save-config').onclick=async()=>{try{state.config=await api('/api/config',{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify(readConfig())});savedConfig=structuredClone(state.config);state.pilotActive=false;syncConfig();notify('Đã lưu cấu hình camera.')}catch(e){notify(e.message,true)}};
$('video-file').onchange = async e => {
  const file = e.target.files[0];
  if (!file) return;
  if (state.pilotActive && savedConfig) {
    state.config = structuredClone(savedConfig);
    state.pilotActive = false;
    $('pilot-source').hidden = true;
    syncConfig();
  }
  const version = clearPreview();
  state.video = null;
  $('start').disabled = true;
  $('video-meta').textContent = file.name;
  try {
    notify('Đang tải và đọc video…');
    const form = new FormData();
    form.append('file', file);
    const video = await api('/api/videos', {method:'POST',body:form});
    if (version !== previewVersion) return;
    state.video = video;
    $('video-meta').textContent = `${video.name} · ${video.id} · ${video.width}×${video.height} · ${video.fps.toFixed(1)} FPS · ${video.frames} khung hình`;
    loadPreview(video.preview_url, version);
    $('start').disabled = ['queued','running'].includes(state.job?.status);
    notify('Đã tải video. Hiệu chỉnh vùng và hướng trước khi phân tích.');
  } catch(err) {
    if (version === previewVersion) notify(err.message, true);
  }
};
function watch(job){state.job=job;state.pollErrors=0;$('job-status').hidden=false;$('start').disabled=true;$('demo').disabled=true;$('real-pilot').disabled=true;$('status-label').textContent='Đang chờ xử lý';poll()}
$('demo').onclick=async()=>{try{watch(await api('/api/demo',{method:'POST'}));notify('Đang chạy mô phỏng. Quỹ đạo được cung cấp sẵn, không dùng mô hình nhận diện.')}catch(e){notify(e.message,true)}};
function showPilot(p){
  if (!p) return;
  const version = clearPreview();
  state.video = null;
  $('video-file').value = '';
  $('video-meta').textContent = '';
  $('start').disabled = true;
  state.draw = null;
  state.points = [];
  state.pilotActive = true;
  state.config = structuredClone(p.camera_config);
  syncConfig();
  $('pilot-source').href = p.video_url;
  $('pilot-source').hidden = false;
  loadPreview(p.preview_url, version);
  notify(p.notice);
}
$('real-pilot').onclick=async()=>{try{const pilot=state.pilots.find(p=>p.id===$('pilot-select').value);showPilot(pilot);watch(await api(`/api/pilots/${pilot.id}/start?model=${encodeURIComponent($('model').value)}`,{method:'POST'}));notify('Đang phân tích video giao thông thật bằng YOLO. Kết quả cần được xem lại.')}catch(e){notify(e.message,true)}};
$('pilot-select').onchange=()=>{const p=state.pilots.find(x=>x.id===$('pilot-select').value);showPilot(p)};
$('start').onclick=async()=>{try{watch(await api('/api/jobs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({video_id:state.video.id,config:readConfig(),model:$('model').value})}))}catch(e){notify(e.message,true)}};
const labels={queued:'Đang chờ',running:'Đang xử lý',completed:'Hoàn tất',failed:'Xử lý thất bại',interrupted:'Đã gián đoạn'};
async function poll(){try{const j=await api(`/api/jobs/${state.job.id}`);state.pollErrors=0;state.job=j;$('status-label').textContent=labels[j.status]||j.status;$('progress').value=j.progress||0;$('status-detail').textContent=j.error||`${j.processed_frames||0} khung hình · ${Math.round((j.progress||0)*100)}%`;if(['queued','running'].includes(j.status))setTimeout(poll,1000);else{$('start').disabled=!state.video;$('demo').disabled=false;$('real-pilot').disabled=!state.pilots.length;if(j.status==='completed'){notify(j.mode==='synthetic'?'Mô phỏng hoàn tất. Kết quả này chỉ kiểm tra phần mềm.':'Xử lý hoàn tất. Hãy xem lại từng sự kiện.');showPage('results')}else notify(j.error||'Tác vụ không hoàn tất.',true)}}catch(e){state.pollErrors=(state.pollErrors||0)+1;if(state.pollErrors<5&&['queued','running'].includes(state.job?.status)){notify(`Lỗi tạm thời khi cập nhật tiến độ (${state.pollErrors}/5): ${e.message}`,true);setTimeout(poll,2000);return}$('demo').disabled=false;$('real-pilot').disabled=!state.pilots.length;$('start').disabled=!state.video;notify(e.message,true)}}
async function loadResults(){state.jobs=await api('/api/jobs');const selected=state.job?.id||$('job-select').value; $('job-select').innerHTML=state.jobs.map(j=>`<option value="${j.id}">${j.mode==='synthetic'?'[Mô phỏng] ':''}${escapeHTML(j.name)} · ${labels[j.status]}</option>`).join('');if(state.jobs.some(j=>j.id===selected))$('job-select').value=selected;await selectJob()}
async function selectJob(){const id=$('job-select').value;if(!id){$('events').innerHTML='<div class="empty">Chưa có lần xử lý nào.</div>';return}const job=state.jobs.find(j=>j.id===id);state.events=await api(`/api/events?job_id=${id}`);$('csv').href=`/api/export.csv?job_id=${id}`;$('pred-json').hidden=job.status!=='completed';$('pred-json').href=`/api/export.json?job_id=${id}`;$('result-notice').textContent=job.notice+(job.error?` · ${job.error}`:'');$('metrics').innerHTML=[['Sự kiện',state.events.length],['FPS xử lý',job.processing_fps??'—'],['Thời gian xử lý',job.elapsed_seconds!=null?`${job.elapsed_seconds}s`:'—']].map(([label,val])=>`<div class="metric"><strong>${val}</strong><span>${label}</span></div>`).join('');$('result-video').removeAttribute('src');$('result-video').load();$('download-video').hidden=!job.output;if(job.output){const url=`/api/media/${id}/${job.output}`;$('result-video').src=url;$('download-video').href=url;$('download-video').download=job.output}$('evidence-detail').innerHTML='';renderEvents()}
function kindLabel(kind){return kind==='red_light'?'Nghi vượt đèn đỏ':'Nghi đi ngược chiều'}
const reviewLabels={pending:'Chờ xem lại',confirmed:'Đã xác nhận',rejected:'Đã bác bỏ'};
function renderEvents(){const items=state.events.filter(e=>(!$('kind-filter').value||e.kind===$('kind-filter').value)&&(!$('review-filter').value||e.review===$('review-filter').value));$('events').innerHTML=items.length?items.map(e=>`<article class="event-card" data-event="${e.id}"><img src="/api/media/${e.job_id}/${e.image}" alt="Minh chứng sự kiện"><div><strong>${kindLabel(e.kind)}</strong><p>Xe #${e.track_id} · ${e.timestamp.toFixed(2)}s trong video · ${escapeHTML(e.zone_id)}</p><span class="badge">${reviewLabels[e.review]}</span></div></article>`).join(''):'<div class="empty">Không có sự kiện khớp bộ lọc.<br>Không có cảnh báo chưa chứng minh video hoàn toàn không vi phạm.</div>';document.querySelectorAll('[data-event]').forEach(el=>el.onclick=()=>showEvidence(el.dataset.event))}
function showEvidence(id){const e=state.events.find(x=>x.id===id);$('evidence-detail').innerHTML=`<h3>${kindLabel(e.kind)} · ${e.timestamp.toFixed(2)}s</h3><img src="/api/media/${e.job_id}/${e.image}" alt="Ảnh minh chứng"><video controls preload="metadata" src="/api/media/${e.job_id}/${e.clip}"></video><p><a href="/api/media/${e.job_id}/${e.clip}" download>Tải clip minh chứng ↗</a></p><p class="muted">Điểm phát hiện xe: ${e.confidence.toFixed(3)}. Đây không phải xác suất xe vi phạm. ${e.evidence_mode==='synthetic'?'Quỹ đạo mô phỏng được cung cấp sẵn.':''}</p><label>Ghi chú xem lại<textarea id="review-note" rows="3" placeholder="Lý do xác nhận hoặc bác bỏ">${escapeHTML(e.review_note)}</textarea></label><div class="actions"><button class="secondary" data-review="confirmed">Xác nhận</button><button data-review="rejected">Bác bỏ</button><button data-review="pending">Chờ xem lại</button></div>`;document.querySelectorAll('[data-review]').forEach(b=>b.onclick=async()=>{try{const value=await api(`/api/events/${id}`,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({status:b.dataset.review,note:$('review-note').value})});state.events=state.events.map(x=>x.id===id?value:x);renderEvents();showEvidence(id)}catch(err){notify(err.message,true)}})}
$('job-select').onchange=()=>selectJob().catch(e=>notify(e.message,true));$('kind-filter').onchange=renderEvents;$('review-filter').onchange=renderEvents;
async function init(){try{const [healthRes,configRes,pilotsRes]=await Promise.allSettled([api('/api/health'),api('/api/config'),api('/api/pilots')]);if(healthRes.status==='rejected')throw healthRes.reason;if(configRes.status==='rejected')throw configRes.reason;const health=healthRes.value,config=configRes.value,pilots=pilotsRes.status==='fulfilled'?pilotsRes.value:[];state.pilots=pilots;$('pilot-select').innerHTML=pilots.map(p=>`<option value="${escapeHTML(p.id)}">${escapeHTML(p.title)}</option>`).join('');$('real-pilot').disabled=!pilots.length;$('pilot-source').hidden=true;savedConfig=structuredClone(config);state.config=structuredClone(config);state.pilotActive=false;syncConfig();$('connection').textContent='Ứng dụng sẵn sàng';if(health.models.length){$('model').innerHTML=health.models.map(m=>`<option>${escapeHTML(m)}</option>`).join('');if(health.default_model&&health.models.includes(health.default_model))$('model').value=health.default_model}else notify('Chưa có trọng số YOLO. Bạn có thể chạy mô phỏng hoặc làm theo models/README.md để cài mô hình.');if(pilotsRes.status==='rejected')notify('Không tải được danh mục video thử nghiệm thật; cấu hình cá nhân vẫn sẵn sàng.',true);}catch(e){$('connection').textContent='Chưa kết nối';notify(e.message,true)}}init();
