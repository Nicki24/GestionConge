/* ================================================================
   GestionConge – Main JavaScript
   ================================================================ */

document.addEventListener('DOMContentLoaded', () => {

  // ── Sidebar toggle ─────────────────────────────────────────
  const sidebar     = document.getElementById('sidebar');
  const mainWrapper = document.getElementById('mainWrapper');
  const sidebarToggle  = document.getElementById('sidebarToggle');
  const topbarToggle   = document.getElementById('topbarToggle');

  // Desktop collapse
  if (sidebarToggle) {
    sidebarToggle.addEventListener('click', () => {
      sidebar.classList.toggle('collapsed');
      mainWrapper.classList.toggle('shifted');
    });
  }

  // Mobile open/close
  let overlay = document.querySelector('.sidebar-overlay');
  if (!overlay) {
    overlay = document.createElement('div');
    overlay.className = 'sidebar-overlay';
    document.body.appendChild(overlay);
  }

  function openMobileSidebar() {
    sidebar.classList.add('mobile-open');
    overlay.classList.add('show');
    document.body.style.overflow = 'hidden';
  }
  function closeMobileSidebar() {
    sidebar.classList.remove('mobile-open');
    overlay.classList.remove('show');
    document.body.style.overflow = '';
  }

  if (topbarToggle) {
    topbarToggle.addEventListener('click', () => {
      if (window.innerWidth <= 768) openMobileSidebar();
      else {
        sidebar.classList.toggle('collapsed');
        mainWrapper.classList.toggle('shifted');
      }
    });
  }
  overlay.addEventListener('click', closeMobileSidebar);

  // ── Clock ──────────────────────────────────────────────────
  function updateClock() {
    const el = document.getElementById('topbarClock');
    if (!el) return;
    const now = new Date();
    el.textContent = now.toLocaleTimeString('fr-FR', { hour:'2-digit', minute:'2-digit', second:'2-digit' });
  }
  updateClock();
  setInterval(updateClock, 1000);

  // Big clock for dashboard widgets
  function updateBigClock() {
    const timeEl = document.getElementById('bigTime');
    const dateEl = document.getElementById('bigDate');
    if (!timeEl) return;
    const now = new Date();
    timeEl.textContent = now.toLocaleTimeString('fr-FR', { hour:'2-digit', minute:'2-digit', second:'2-digit' });
    if (dateEl) {
      dateEl.textContent = now.toLocaleDateString('fr-FR', {
        weekday:'long', year:'numeric', month:'long', day:'numeric'
      });
    }
  }
  updateBigClock();
  setInterval(updateBigClock, 1000);

  // ── Notification count (polling) ───────────────────────────
  function fetchNotifCount() {
    fetch('/notifications/count')
      .then(r => r.json())
      .then(data => {
        const badge = document.getElementById('notifCount');
        const dot   = document.getElementById('notifDot');
        if (data.count > 0) {
          if (badge) { badge.textContent = data.count; badge.style.display = 'inline-block'; }
          if (dot)   dot.style.display = 'block';
        } else {
          if (badge) badge.style.display = 'none';
          if (dot)   dot.style.display = 'none';
        }
      })
      .catch(() => {});
  }
  fetchNotifCount();
  setInterval(fetchNotifCount, 30000);

  // ── Flash auto-dismiss ─────────────────────────────────────
  document.querySelectorAll('.flash').forEach(el => {
    setTimeout(() => {
      el.style.opacity = '0';
      el.style.transform = 'translateY(-8px)';
      el.style.transition = 'all 0.4s ease';
      setTimeout(() => el.remove(), 400);
    }, 4500);
  });

  // ── Delete confirm modal ───────────────────────────────────
  document.querySelectorAll('[data-confirm]').forEach(btn => {
    btn.addEventListener('click', e => {
      e.preventDefault();
      const msg       = btn.dataset.confirm || 'Confirmer cette action ?';
      const form      = btn.closest('form') || document.getElementById(btn.dataset.form);
      createConfirmModal(msg, () => form.submit());
    });
  });

  function createConfirmModal(message, onConfirm) {
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay show';
    overlay.innerHTML = `
      <div class="modal">
        <div class="modal-title"><i class="fas fa-exclamation-triangle"></i> Confirmation</div>
        <div class="modal-body">${message}</div>
        <div class="modal-actions">
          <button class="btn btn-secondary btn-cancel">Annuler</button>
          <button class="btn btn-danger btn-confirm">Confirmer</button>
        </div>
      </div>`;
    document.body.appendChild(overlay);
    overlay.querySelector('.btn-cancel').onclick  = () => overlay.remove();
    overlay.querySelector('.btn-confirm').onclick = () => { overlay.remove(); onConfirm(); };
    overlay.addEventListener('click', e => { if (e.target === overlay) overlay.remove(); });
  }

  // ── Validate modal (approve / refuse) ─────────────────────
  document.querySelectorAll('[data-validate]').forEach(btn => {
    btn.addEventListener('click', e => {
      e.preventDefault();
      const id     = btn.dataset.validate;
      const action = btn.dataset.action;   // 'approuver' | 'refuser'
      const url    = btn.dataset.url;
      createValidateModal(id, action, url);
    });
  });

  function createValidateModal(id, action, url) {
    const isApprove = action === 'approuver';
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay show';
    overlay.innerHTML = `
      <div class="modal validate-modal">
        <div class="modal-title" style="color:${isApprove ? 'var(--success)' : 'var(--danger)'}">
          <i class="fas ${isApprove ? 'fa-check-circle' : 'fa-times-circle'}"></i>
          ${isApprove ? 'Approuver' : 'Refuser'} la demande
        </div>
        <form method="POST" action="${url}">
          <div class="form-group" style="margin-bottom:14px">
            <label>Commentaire (optionnel)</label>
            <textarea name="commentaire" class="form-control" rows="3" placeholder="Ajouter un commentaire..."></textarea>
          </div>
          <input type="hidden" name="action" value="${action}"/>
          <div class="modal-actions">
            <button type="button" class="btn btn-secondary btn-cancel">Annuler</button>
            <button type="submit" class="btn ${isApprove ? 'btn-success' : 'btn-danger'}">
              ${isApprove ? 'Approuver' : 'Refuser'}
            </button>
          </div>
        </form>
      </div>`;
    document.body.appendChild(overlay);
    overlay.querySelector('.btn-cancel').onclick = () => overlay.remove();
    overlay.addEventListener('click', e => { if (e.target === overlay) overlay.remove(); });
  }

  // ── Password toggle ────────────────────────────────────────
  document.querySelectorAll('.toggle-password').forEach(btn => {
    btn.addEventListener('click', () => {
      const input = btn.previousElementSibling || btn.parentElement.querySelector('input');
      if (!input) return;
      const isPass = input.type === 'password';
      input.type   = isPass ? 'text' : 'password';
      btn.classList.toggle('fa-eye', !isPass);
      btn.classList.toggle('fa-eye-slash', isPass);
    });
  });

  // ── Date calc for congé form ───────────────────────────────
  const dateDebut = document.getElementById('date_debut');
  const dateFin   = document.getElementById('date_fin');
  const nbJours   = document.getElementById('nombre_jours_display');
  function calcJours() {
    if (!dateDebut || !dateFin || !nbJours) return;
    if (dateDebut.value) {
      dateFin.min = dateDebut.value;
    }
    const d1 = new Date(dateDebut.value);
    const d2 = new Date(dateFin.value);
    if (d2 >= d1) {
      const diff = Math.round((d2 - d1) / 86400000) + 1;
      nbJours.textContent = diff + ' jour' + (diff > 1 ? 's' : '');
    } else {
      nbJours.textContent = '–';
    }
  }
  if (dateDebut) dateDebut.addEventListener('change', calcJours);
  if (dateFin)   dateFin.addEventListener('change', calcJours);

});
