// Copy-to-clipboard feedback
document.addEventListener('click', e=>{
  if(e.target.matches('[data-copy]')){
    const btn = e.target;
    const text = btn.getAttribute('data-copy') || '';
    navigator.clipboard.writeText(text).then(()=>{
      const old = btn.textContent;
      btn.textContent = '✅ Copied!';
      setTimeout(()=> btn.textContent = old, 1200);
    });
  }
});

// Subtle nav glow on hover
document.querySelectorAll('.nav a').forEach(a=>{
  a.addEventListener('mouseenter', ()=> a.style.boxShadow='0 0 16px rgba(56,189,248,.35)');
  a.addEventListener('mouseleave', ()=> a.style.boxShadow='none');
});
