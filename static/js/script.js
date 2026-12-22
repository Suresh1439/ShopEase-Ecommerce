document.querySelectorAll('.dismiss').forEach(button=>button.addEventListener('click',()=>button.closest('.flash').remove()));
const menu=document.querySelector('.menu-toggle');
if(menu)menu.addEventListener('click',()=>{const nav=document.querySelector('.nav');const open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open))});
document.querySelectorAll('[data-confirm]').forEach(button=>button.addEventListener('click',event=>{if(!window.confirm(button.dataset.confirm))event.preventDefault()}));
