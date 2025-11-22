// Site UI script: sidebar toggle, dark mode toggle, responsive behavior
(function(){
  const body = document.documentElement;
  const sidebar = document.querySelector('.sidebar');
  const collapseBtn = document.querySelector('#sidebar-toggle');
  const mobileToggle = document.querySelector('#mobile-menu-toggle');
  const themeToggle = document.querySelector('#theme-toggle');

  // Restore theme
  const savedTheme = localStorage.getItem('site-theme');
  if(savedTheme) body.setAttribute('data-theme', savedTheme);

  function setTheme(theme){
    if(theme) body.setAttribute('data-theme', theme);
    else body.removeAttribute('data-theme');
    localStorage.setItem('site-theme', theme || '');
  }

  if(themeToggle){
    themeToggle.addEventListener('click', ()=>{
      const current = body.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      setTheme(current);
    });
  }

  if(collapseBtn && sidebar){
    collapseBtn.addEventListener('click', ()=>{
      sidebar.classList.toggle('collapsed');
    });
  }

  if(mobileToggle && sidebar){
    mobileToggle.addEventListener('click', ()=>{
      sidebar.classList.toggle('open');
    });
  }

  // Close sidebar on small screens when clicking outside
  document.addEventListener('click', (e)=>{
    if(window.innerWidth <= 720 && sidebar && sidebar.classList.contains('open')){
      const inside = sidebar.contains(e.target) || (mobileToggle && mobileToggle.contains(e.target));
      if(!inside) sidebar.classList.remove('open');
    }
  });

  // Smooth transition for card interactions (already CSS), nothing else needed
})();

// Lightbox: delegate to images inside .media-images
(function(){
  const docEl = document.documentElement;

  function buildOverlay(){
    let overlay = document.querySelector('.lightbox-overlay');
    if(overlay) return overlay;
    overlay = document.createElement('div');
    overlay.className = 'lightbox-overlay';
    overlay.innerHTML = '<button class="lightbox-close" aria-label="关闭">✕</button><img class="lightbox-img" src="" alt="放大图">';
    document.body.appendChild(overlay);
    return overlay;
  }

  function openLightbox(src, alt){
    const overlay = buildOverlay();
    const img = overlay.querySelector('.lightbox-img');
    img.src = src;
    img.alt = alt || '';
    overlay.classList.add('open');
    docEl.classList.add('no-scroll');
  }

  function closeLightbox(){
    const overlay = document.querySelector('.lightbox-overlay');
    if(!overlay) return;
    overlay.classList.remove('open');
    docEl.classList.remove('no-scroll');
    const img = overlay.querySelector('.lightbox-img');
    if(img) img.src = '';
  }

  document.addEventListener('click', function(e){
    // open
    const img = e.target.closest && e.target.closest('.media-images img');
    if(img){
      const src = img.dataset.full || img.src;
      openLightbox(src, img.alt);
      return;
    }
    // close when clicking overlay background or close button
    if(e.target.classList && (e.target.classList.contains('lightbox-overlay') || e.target.classList.contains('lightbox-close'))){
      closeLightbox();
      return;
    }
  });

  // close on ESC
  document.addEventListener('keydown', function(e){
    if(e.key === 'Escape') closeLightbox();
  });
})();
