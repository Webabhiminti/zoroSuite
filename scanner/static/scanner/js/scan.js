const cameraBtn = document.getElementById('camera-btn');
const camWrap = document.getElementById('cam-wrap');
const video = document.getElementById('video');
const snapBtn = document.getElementById('snap');
const closeBtn = document.getElementById('close-cam');
const canvas = document.getElementById('canvas');
const form = document.getElementById('scan-form');

let stream;

async function startCam(){
  try{
    stream = await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'}});
    video.srcObject = stream;
    camWrap.style.display = 'block';
  }catch(err){
    alert('Could not access camera: ' + err.message);
  }
}
function stopCam(){
  if(stream){ stream.getTracks().forEach(t=>t.stop()); }
  camWrap.style.display = 'none';
}
cameraBtn?.addEventListener('click', startCam);
closeBtn?.addEventListener('click', stopCam);

snapBtn?.addEventListener('click', async (e)=>{
  e.preventDefault();
  const w = video.videoWidth, h = video.videoHeight;
  if(!w || !h){ alert('Camera not ready'); return; }
  canvas.width = w; canvas.height = h;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(video, 0, 0, w, h);
  canvas.toBlob(async (blob)=>{
    if(!blob){ alert('Capture failed'); return; }
    const file = new File([blob], 'capture.png', {type:'image/png'});
    const fd = new FormData(form);
    fd.set('image', file);
    const resp = await fetch(window.location.href, {method:'POST', body:fd, headers:{'X-Requested-With':'fetch'}});
    const html = await resp.text();
    document.open(); document.write(html); document.close();
  }, 'image/png');
});
