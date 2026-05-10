document.addEventListener('DOMContentLoaded', () => {
  drawBarChart();
  drawDonutChart();
  animateProgressBars();
});

function drawBarChart() {
  const canvas = document.getElementById('barChart');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const W = canvas.parentElement.offsetWidth || 340;
  const H = 160;
  canvas.width = W; canvas.height = H;
  const data = [20, 28, 35, 30, 50, 38, 44];
  const labels = ['1.05','1.05','1.05','1.05','1.05','1.05','1.05'];
  const max = Math.max(...data);
  const padX=22, padB=28, padT=10;
  const chartW=W-padX*2, chartH=H-padB-padT;
  const gap=chartW/data.length, barW=gap*0.5;
  // Grid
  ctx.strokeStyle='rgba(255,255,255,0.04)'; ctx.lineWidth=1;
  for(let i=0;i<=5;i++){ const y=padT+(chartH/5)*i; ctx.beginPath(); ctx.moveTo(padX,y); ctx.lineTo(W-padX,y); ctx.stroke(); }
  // Y labels
  ctx.fillStyle='rgba(255,255,255,0.2)'; ctx.font='9px Sora,sans-serif'; ctx.textAlign='right';
  [50,40,30,20,10,0].forEach((v,i)=>{ ctx.fillText(v,padX-4,padT+(chartH/5)*i+4); });
  // Bars
  data.forEach((val,i)=>{
    const x=padX+i*gap+gap/2-barW/2;
    const bH=(val/max)*chartH, y=padT+chartH-bH;
    const grad=ctx.createLinearGradient(x,y,x,y+bH);
    if(i===4){ grad.addColorStop(0,'rgba(224,64,251,0.95)'); grad.addColorStop(1,'rgba(124,58,237,0.3)'); ctx.shadowColor='rgba(224,64,251,0.5)'; ctx.shadowBlur=16; }
    else { grad.addColorStop(0,'rgba(224,64,251,0.38)'); grad.addColorStop(1,'rgba(124,58,237,0.08)'); ctx.shadowBlur=0; }
    ctx.fillStyle=grad;
    ctx.beginPath();
    const r=3; ctx.moveTo(x+r,y); ctx.lineTo(x+barW-r,y); ctx.quadraticCurveTo(x+barW,y,x+barW,y+r); ctx.lineTo(x+barW,y+bH); ctx.lineTo(x,y+bH); ctx.lineTo(x,y+r); ctx.quadraticCurveTo(x,y,x+r,y); ctx.closePath(); ctx.fill();
    ctx.shadowBlur=0;
    ctx.fillStyle='rgba(255,255,255,0.2)'; ctx.font='9px Sora,sans-serif'; ctx.textAlign='center';
    ctx.fillText(labels[i],x+barW/2,H-8);
  });
}

function drawDonutChart() {
  const canvas=document.getElementById('donutChart');
  if(!canvas) return;
  const ctx=canvas.getContext('2d');
  canvas.width=90; canvas.height=90;
  const cx=45,cy=45,r=32,lw=10;
  const segs=[{pct:0.67,color:'#e040fb'},{pct:0.17,color:'#f06292'},{pct:0.16,color:'#2a2a3a'}];
  let start=-Math.PI/2;
  ctx.lineWidth=lw; ctx.lineCap='butt';
  segs.forEach(({pct,color})=>{
    const end=start+Math.PI*2*pct;
    ctx.beginPath(); ctx.arc(cx,cy,r,start,end); ctx.strokeStyle=color;
    if(color==='#e040fb'){ ctx.shadowColor='rgba(224,64,251,0.5)'; ctx.shadowBlur=10; }
    else ctx.shadowBlur=0;
    ctx.stroke(); start=end+0.04;
  });
}

function animateProgressBars() {
  const bars=document.querySelectorAll('.p-bar,.progress-bar,.confidence-bar,.talk-bar-r,.listen-bar-r');
  bars.forEach(b=>{ const t=b.style.width; b.style.width='0%'; setTimeout(()=>{ b.style.transition='width 0.85s cubic-bezier(0.16,1,0.3,1)'; b.style.width=t; },120); });
}

function switchTab(btn, type) {
  btn.closest('.tab-group').querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));
  btn.classList.add('active');
}
