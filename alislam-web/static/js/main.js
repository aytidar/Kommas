// Al-Islam Yogyakarta — Main JS

// ── Mobile Menu ───────────────────────────────────────────────────────────────
const hamburger = document.getElementById('hamburger');
const mobileNav = document.getElementById('mobile-nav');
if (hamburger && mobileNav) {
  hamburger.addEventListener('click', () => {
    hamburger.classList.toggle('open');
    mobileNav.classList.toggle('show');
    hamburger.setAttribute('aria-expanded', mobileNav.classList.contains('show'));
  });
}

// ── Active nav link ───────────────────────────────────────────────────────────
document.querySelectorAll('#main-nav a, #mobile-nav a').forEach(link => {
  if (link.href === location.href || (link.href !== location.origin + '/' && location.pathname.startsWith(new URL(link.href).pathname))) {
    link.classList.add('active');
  }
});

// ── Scroll to top ─────────────────────────────────────────────────────────────
const scrollBtn = document.getElementById('scroll-top');
if (scrollBtn) {
  scrollBtn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
}

// ── Copy rekening ─────────────────────────────────────────────────────────────
document.querySelectorAll('[data-copy-rekening]').forEach(btn => {
  btn.addEventListener('click', async () => {
    const norek = btn.closest('[data-rekening]')?.dataset.rekening || btn.dataset.copyRekening;
    if (!norek) return;
    try {
      await navigator.clipboard.writeText(norek);
      const orig = btn.textContent;
      btn.textContent = '✓ Tersalin!';
      btn.disabled = true;
      setTimeout(() => { btn.textContent = orig; btn.disabled = false; }, 2000);
    } catch (e) {
      // fallback
      const ta = document.createElement('textarea');
      ta.value = norek;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      document.body.removeChild(ta);
      btn.textContent = '✓ Tersalin!';
      setTimeout(() => btn.textContent = 'Salin nomor rekening', 2000);
    }
  });
});

// ── Auto-fill donation target from kebutuhan card ────────────────────────────
document.querySelectorAll('[data-donasi-untuk]').forEach(btn => {
  btn.addEventListener('click', () => {
    const target = document.getElementById('donasi-form-section');
    const tujuanSelect = document.getElementById('tujuan');
    const kebutuhanInput = document.getElementById('kebutuhan_id');
    if (tujuanSelect) {
      const val = btn.dataset.donasiUntuk;
      Array.from(tujuanSelect.options).forEach(opt => {
        if (opt.value === val) opt.selected = true;
      });
    }
    if (kebutuhanInput) {
      kebutuhanInput.value = btn.dataset.kebutuhanId || '';
    }
    target?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
});

// ── Lazy-load videos (karya anak) ─────────────────────────────────────────────
document.querySelectorAll('.video-thumb').forEach(thumb => {
  thumb.addEventListener('click', () => {
    const card = thumb.closest('.video-card');
    const iframeWrap = card?.querySelector('.video-iframe-wrap');
    const url = thumb.dataset.videoUrl;
    if (!iframeWrap || !url) return;
    const iframe = iframeWrap.querySelector('iframe');
    if (iframe) {
      iframe.src = getEmbedUrl(url);
    }
    thumb.style.display = 'none';
    iframeWrap.style.display = 'block';
  });
});

function getEmbedUrl(url) {
  if (!url) return '';
  // YouTube
  const ytMatch = url.match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?v=|embed\/|shorts\/))([\w-]+)/);
  if (ytMatch) return `https://www.youtube.com/embed/${ytMatch[1]}?autoplay=1`;
  // Instagram (reel/post embed)
  if (url.includes('instagram.com')) {
    const cleanUrl = url.replace(/\/$/, '');
    return cleanUrl + '/embed/';
  }
  return url;
}

function getYtThumbnail(url) {
  if (!url) return '';
  const ytMatch = url.match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?v=|embed\/|shorts\/))([\w-]+)/);
  if (ytMatch) return `https://img.youtube.com/vi/${ytMatch[1]}/hqdefault.jpg`;
  return '';
}

// ── Share button ──────────────────────────────────────────────────────────────
const shareWebBtn = document.getElementById('share-web');
if (shareWebBtn) {
  shareWebBtn.addEventListener('click', async () => {
    const data = {
      title: shareWebBtn.dataset.title || document.title,
      text: shareWebBtn.dataset.text || '',
      url: location.href,
    };
    if (navigator.share) {
      try { await navigator.share(data); } catch (e) {}
    } else {
      try {
        await navigator.clipboard.writeText(location.href);
        const orig = shareWebBtn.textContent;
        shareWebBtn.textContent = '✓ Tautan disalin!';
        setTimeout(() => shareWebBtn.textContent = orig, 2000);
      } catch (e) {}
    }
  });
}

const copyLinkBtn = document.getElementById('copy-link');
if (copyLinkBtn) {
  copyLinkBtn.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(location.href);
      const orig = copyLinkBtn.textContent;
      copyLinkBtn.textContent = '✓ Disalin!';
      setTimeout(() => copyLinkBtn.textContent = orig, 2000);
    } catch (e) {}
  });
}

// ── QRIS download ─────────────────────────────────────────────────────────────
const qrisDownloadBtn = document.getElementById('download-qris');
if (qrisDownloadBtn) {
  qrisDownloadBtn.addEventListener('click', () => {
    const imgSrc = document.getElementById('qris-img')?.src;
    if (!imgSrc) return;
    const a = document.createElement('a');
    a.href = imgSrc;
    a.download = 'QRIS-Al-Islam.png';
    a.click();
  });
}

// ── Nominal formatter ─────────────────────────────────────────────────────────
const nominalInput = document.getElementById('nominal');
if (nominalInput) {
  nominalInput.addEventListener('input', (e) => {
    let raw = e.target.value.replace(/\D/g, '');
    e.target.value = raw ? parseInt(raw, 10).toLocaleString('id-ID') : '';
  });
  nominalInput.form?.addEventListener('submit', () => {
    nominalInput.value = nominalInput.value.replace(/\./g, '');
  });
}

// ── Transparansi chart (bar) ──────────────────────────────────────────────────
function initTransChart() {
  const canvas = document.getElementById('trans-chart');
  if (!canvas) return;
  const labels = JSON.parse(canvas.dataset.labels || '[]');
  const data = JSON.parse(canvas.dataset.values || '[]');
  if (!labels.length) return;

  const max = Math.max(...data, 1);
  const container = canvas.closest('.chart-container');
  if (!container) return;

  container.innerHTML = '';
  const wrap = document.createElement('div');
  wrap.style.cssText = 'display:flex;align-items:flex-end;gap:8px;height:140px;padding:0 8px;';

  labels.forEach((label, i) => {
    const pct = Math.max(4, (data[i] / max) * 100);
    const col = document.createElement('div');
    col.style.cssText = `flex:1;display:flex;flex-direction:column;align-items:center;gap:4px;`;
    col.innerHTML = `
      <span style="font-size:.7rem;color:#4b5563;font-weight:600;">${formatRp(data[i])}</span>
      <div style="width:100%;height:${pct}%;background:linear-gradient(180deg,#40916c,#2d6a4f);border-radius:4px 4px 0 0;" title="${label}: ${formatRp(data[i])}"></div>
      <span style="font-size:.68rem;color:#9ca3af;text-align:center;">${label}</span>
    `;
    wrap.appendChild(col);
  });
  container.appendChild(wrap);
}

function formatRp(n) {
  if (n >= 1000000) return 'Rp' + (n/1000000).toFixed(1) + 'jt';
  if (n >= 1000) return 'Rp' + (n/1000).toFixed(0) + 'rb';
  return 'Rp' + n;
}

document.addEventListener('DOMContentLoaded', initTransChart);

// ── Add transparansi rincian row ──────────────────────────────────────────────
const addRincianBtn = document.getElementById('add-rincian');
if (addRincianBtn) {
  addRincianBtn.addEventListener('click', () => {
    const container = document.getElementById('rincian-container');
    const row = document.createElement('div');
    row.className = 'form-row rincian-row';
    row.innerHTML = `
      <div class="form-group"><input class="form-control" name="rincian_nama" placeholder="Nama kategori" /></div>
      <div class="form-group" style="display:flex;gap:.5rem;">
        <input class="form-control" name="rincian_nominal" placeholder="Nominal" style="flex:1;" />
        <button type="button" class="btn btn-sm" style="background:#fee2e2;color:#991b1b;padding:.45rem .75rem;" onclick="this.closest('.rincian-row').remove()">✕</button>
      </div>
    `;
    container.appendChild(row);
  });
}
