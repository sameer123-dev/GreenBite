document.addEventListener('DOMContentLoaded',()=>{
  // Keep the mobile navigation accessible after a link is selected.
  document.querySelectorAll('.nav-links a').forEach(link=>link.addEventListener('click',()=>document.querySelector('.nav-links')?.classList.remove('open')));
  // Prevent accidental duplicate submission on slower connections.
  document.querySelectorAll('form').forEach(form=>form.addEventListener('submit',()=>{
    const button=form.querySelector('button[type="submit"],button:not([type])');
    if(button){button.dataset.originalText=button.innerHTML;button.disabled=true;button.innerHTML='Please wait…';}
  }));
  // Set a sensible minimum for pickup deadlines using the browser's local time.
  const deadline=document.querySelector('input[name="pickup_deadline"]');
  if(deadline){const d=new Date();d.setMinutes(d.getMinutes()-d.getTimezoneOffset());deadline.min=d.toISOString().slice(0,16);}
});
