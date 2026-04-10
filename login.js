const video   = document.getElementById('video');
const canvas  = document.getElementById('canvas');
const scan    = document.getElementById('scanLine');
const idle    = document.getElementById('idleOverlay');
const btnS    = document.getElementById('btnStart');
const btnC    = document.getElementById('btnCapture');
const btnR    = document.getElementById('btnRetry');
const bar     = document.getElementById('bar');
const status  = document.getElementById('status');
let stream    = null;

function setStatus(msg, cls='') {
  status.textContent = msg;
  status.className = 'status ' + cls;
}
function setBar(pct) {
  bar.classList.remove('swim');
  bar.style.width = pct + '%';
}
function setBarSwim() {
  bar.classList.add('swim');
  bar.style.width = '';
}

async function startCam() {
  setStatus('Asking the ocean for permission...', 'info');
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode:'user', width:{ideal:640}, height:{ideal:480} }, audio: false });
    video.srcObject = stream;
    await video.play();
    idle.classList.add('gone');
    scan.classList.add('on');
    btnS.disabled = true;
    btnC.disabled = false;
    setStatus('Hold still — face the current!', 'info');
    setBar(33);
  } catch(e) {
    setStatus('Camera blocked: ' + e.message, 'error');
  }
}

async function capture() {
  if (!stream) return;
  canvas.width  = video.videoWidth  || 640;
  canvas.height = video.videoHeight || 480;
  canvas.getContext('2d').drawImage(video, 0, 0);
  const dataURL = canvas.toDataURL('image/jpeg', 0.92);

  btnC.disabled = true; btnS.disabled = true;
  scan.classList.remove('on');
  setStatus('Diving deep to match your face...', 'info');
  setBarSwim();

  try {
    const res  = await fetch('/auth/login', { method:'POST', headers:{'Content-Type':'application/json'}, credentials:'include', body: JSON.stringify({image: dataURL}) });
    const data = await res.json();
    if (res.ok && data.success) {
      setBar(100);
      setStatus('🐬 Welcome, ' + data.name + '!  ELO: ' + data.elo_rating, 'ok');
      stopStream();
      setTimeout(() => window.location.href = '/lobby', 1400);
    } else {
      throw new Error(data.detail || 'The ocean does not recognise you.');
    }
  } catch(e) {
    setBar(0);
    setStatus('🦈 ' + e.message, 'error');
    btnR.style.display = 'block';
    btnC.style.display = 'none';
  }
}

function reset() {
  setStatus('Wake the camera to try again!', '');
  setBar(0);
  btnS.disabled = false;
  btnC.disabled = true;
  btnC.style.display = 'block';
  btnR.style.display = 'none';
  stopStream();
  idle.classList.remove('gone');
  scan.classList.remove('on');
}

function stopStream() {
  if (stream) { stream.getTracks().forEach(t => t.stop()); stream = null; }
  scan.classList.remove('on');
}

window.addEventListener('beforeunload', stopStream);