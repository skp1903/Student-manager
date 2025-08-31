// Simple modal handler
document.addEventListener('DOMContentLoaded', function(){
  const addBtn = document.getElementById('addBtn');
  const searchBtn = document.getElementById('searchBtn');
  const addModal = document.getElementById('addModal');
  const searchModal = document.getElementById('searchModal');
  const closes = document.querySelectorAll('[data-close]');
  if(addBtn) addBtn.addEventListener('click', ()=> addModal.setAttribute('aria-hidden','false'));
  if(searchBtn) searchBtn.addEventListener('click', ()=> searchModal.setAttribute('aria-hidden','false'));
  closes.forEach(b=> b.addEventListener('click', (e)=> e.target.closest('.modal').setAttribute('aria-hidden','true')));
  // close on overlay click
  document.querySelectorAll('.modal').forEach(m=>{
    m.addEventListener('click', (e)=>{ if(e.target===m) m.setAttribute('aria-hidden','true'); });
  });
});
