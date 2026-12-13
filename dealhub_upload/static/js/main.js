/**
 * 鈔捷徑前端互動核心腳本
 * 支援 RESTful API 無重整篩選排序、安全核銷彈窗、QR Code 產生與門市驗票
 */

function escapeHtml(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function renderQrCode(containerId, text, size = 148) {
  const el = document.getElementById(containerId);
  if (!el) return;
  el.innerHTML = '';

  if (typeof QRCode !== 'undefined') {
    new QRCode(el, {
      text: text,
      width: size,
      height: size,
      colorDark: '#0f172a',
      colorLight: '#ffffff',
      correctLevel: QRCode.CorrectLevel.M
    });
  } else {
    el.innerHTML = `<div class="small text-muted px-3 py-2 font-monospace">${escapeHtml(text)}</div>`;
  }
}

document.addEventListener('DOMContentLoaded', function () {
  // 1. 自動計算商家折價金額 (原價 - 特價)
  const origPriceInput = document.getElementById('original_price');
  const discPriceInput = document.getElementById('discount_price');
  const savingsInput = document.getElementById('savings_amount');

  function calculateSavings() {
    if (origPriceInput && discPriceInput && savingsInput) {
      const orig = parseFloat(origPriceInput.value) || 0;
      const disc = parseFloat(discPriceInput.value) || 0;
      if (orig > 0 && disc > 0 && orig > disc) {
        savingsInput.value = (orig - disc).toFixed(1);
      }
    }
  }

  if (origPriceInput && discPriceInput) {
    origPriceInput.addEventListener('input', calculateSavings);
    discPriceInput.addEventListener('input', calculateSavings);
  }

  // 2. 商家建立優惠券日期防呆驗證
  const form = document.querySelector('form.coupon-form');
  if (form) {
    form.addEventListener('submit', function (e) {
      const start = document.getElementById('start_date');
      const end = document.getElementById('end_date');
      if (start && end && start.value && end.value) {
        if (new Date(end.value) <= new Date(start.value)) {
          e.preventDefault();
          alert('結束時間必須晚於開始時間！');
        }
      }
    });
  }

  // 3. 首頁 RESTful API 無重整篩選、搜尋與排序
  initIndexDynamicFilters();
});

function initIndexDynamicFilters() {
  const grid = document.getElementById('couponGrid');
  const sortSelect = document.getElementById('couponSortSelect');
  const searchForm = document.getElementById('couponSearchForm');
  const searchInput = document.getElementById('couponSearchInput');
  const categoryPills = document.querySelectorAll('.category-pill[data-category-slug]');

  if (!grid || !sortSelect) return;

  let activeCategory = searchForm?.dataset.currentCategory || '';

  async function loadCoupons() {
    const q = (searchInput?.value || '').trim();
    const sort = sortSelect.value || 'newest';

    const params = new URLSearchParams();
    if (activeCategory) params.set('category', activeCategory);
    if (q) params.set('q', q);
    if (sort && sort !== 'newest') params.set('sort', sort);

    // 同步更新網址參數 (不重整頁面)
    const nextUrl = params.toString() ? `/?${params.toString()}` : '/';
    window.history.replaceState({}, '', nextUrl);

    grid.style.opacity = '0.55';
    try {
      const res = await fetch(`/api/v1/coupons?${params.toString()}`, {
        headers: { 'Accept': 'application/json' }
      });
      const data = await res.json();
      if (res.ok && data.success) {
        renderCouponGrid(data.coupons, q);
      }
    } catch (err) {
      console.error('載入優惠列表失敗:', err);
    } finally {
      grid.style.opacity = '1';
    }
  }

  function renderCouponGrid(coupons, queryText) {
    const countEl = document.getElementById('couponCount');
    const queryHintEl = document.getElementById('searchQueryHint');
    if (countEl) countEl.innerText = coupons.length;
    if (queryHintEl) {
      queryHintEl.innerText = queryText ? `（關鍵字：「${queryText}」）` : '';
    }

    if (!coupons.length) {
      grid.innerHTML = `
        <div class="col-12 text-center py-5">
          <div class="text-muted fs-1 mb-3"><i class="bi bi-emoji-smile"></i></div>
          <h4 class="text-secondary">目前該條件尚無符合的活動</h4>
          <p class="text-muted">請嘗試切換「速食」或「飲料」分類，或清除搜尋關鍵字。</p>
          <a href="/" class="btn btn-outline-primary rounded-pill px-4">查看全部優惠</a>
        </div>
      `;
      return;
    }

    grid.innerHTML = coupons.map(c => {
      const percent = c.total_quantity > 0
        ? Math.min(100, (c.redeemed_count / c.total_quantity) * 100)
        : 0;
      const catIcon = c.category_name === '飲料' ? 'bi-cup-straw' : 'bi-egg-fried';
      const logoUrl = c.merchant_logo || 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=100&auto=format&fit=crop&q=60';
      const endDate = (c.end_date || '').split(' ')[0];

      const promoBlock = c.promo_code
        ? `<div class="d-flex align-items-center justify-content-between bg-warning-subtle border border-warning-subtle rounded-3 px-2 py-1 mb-3 small">
             <span class="text-warning-emphasis fw-semibold"><i class="bi bi-upc-scan me-1"></i>門市代碼</span>
             <span class="font-monospace fw-bold text-dark">${escapeHtml(c.promo_code)}</span>
           </div>`
        : '';

      const actionBtn = c.is_valid_now
        ? `<button type="button" class="btn btn-warning btn-sm rounded-pill px-3 fw-bold flex-grow-1 text-dark"
                   data-coupon-id="${c.id}"
                   data-title="${escapeHtml(c.title)}"
                   data-savings="${parseInt(c.savings_amount, 10) || 0}"
                   data-merchant="${escapeHtml(c.merchant_name)}"
                   data-promo-code="${escapeHtml(c.promo_code || '')}"
                   data-external-url="${escapeHtml(c.external_url || '')}"
                   onclick="openRedeemModalFromBtn(this)">
             <i class="bi bi-qr-code-scan me-1"></i>立即使用
           </button>`
        : `<button class="btn btn-secondary btn-sm rounded-pill px-3 flex-grow-1" disabled>
             ${c.remaining_quantity <= 0 ? '已兌換完畢' : '已逾期/未開始'}
           </button>`;

      return `
        <div class="col-lg-4 col-md-6">
          <div class="coupon-card">
            <div class="coupon-image-wrapper">
              <img src="${escapeHtml(c.image_url)}" alt="${escapeHtml(c.title)}" loading="lazy">
              <div class="savings-tag">
                <i class="bi bi-tag-fill me-1"></i>${escapeHtml(c.discount_tag)}
              </div>
              <div class="category-tag">
                <i class="bi ${catIcon} me-1"></i>${escapeHtml(c.category_name)}
              </div>
            </div>
            <div class="p-3 flex-grow-1 d-flex flex-column justify-content-between">
              <div>
                <div class="d-flex align-items-center gap-2 mb-2">
                  <img src="${escapeHtml(logoUrl)}" alt="${escapeHtml(c.merchant_name)}" class="merchant-avatar">
                  <span class="text-secondary small fw-semibold">${escapeHtml(c.merchant_name)}</span>
                </div>
                <h5 class="fw-bold text-dark mb-2 text-truncate" title="${escapeHtml(c.title)}">
                  ${escapeHtml(c.title)}
                </h5>
                <p class="text-muted small mb-3" style="height: 40px; overflow: hidden; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;">
                  ${escapeHtml(c.description || '')}
                </p>
                <div class="bg-light p-2 rounded-3 mb-3 d-flex align-items-baseline justify-content-between">
                  <div>
                    <span class="text-muted text-decoration-line-through small me-2">原價 NT$${parseInt(c.original_price, 10) || 0}</span>
                    <span class="fs-5 fw-bolder text-danger">特價 NT$${parseInt(c.discount_price, 10) || 0}</span>
                  </div>
                  <div class="badge bg-success-subtle text-success fw-bold">
                    現省 NT$${parseInt(c.savings_amount, 10) || 0}
                  </div>
                </div>
                <div class="mb-3">
                  <div class="d-flex justify-content-between small text-secondary mb-1">
                    <span>限量額度</span>
                    <span>剩餘 <strong id="remain-qty-${c.id}">${c.remaining_quantity}</strong> / ${c.total_quantity} 份</span>
                  </div>
                  <div class="progress" style="height: 6px;">
                    <div class="progress-bar bg-warning" role="progressbar" style="width: ${percent}%"></div>
                  </div>
                </div>
                <div class="d-flex align-items-center gap-1 text-muted small mb-2">
                  <i class="bi bi-clock-history text-secondary"></i>
                  <span>有效至：${escapeHtml(endDate)}</span>
                  <span class="badge bg-secondary-subtle text-secondary ms-auto">單人限 ${c.max_per_user} 次</span>
                </div>
                ${promoBlock}
              </div>
              <div class="d-flex gap-2 pt-2 border-top">
                <a href="/coupon/${c.id}" class="btn btn-outline-secondary btn-sm rounded-pill px-3 flex-grow-1">
                  條款規範
                </a>
                ${actionBtn}
              </div>
            </div>
          </div>
        </div>
      `;
    }).join('');
  }

  sortSelect.addEventListener('change', loadCoupons);

  if (searchForm) {
    searchForm.addEventListener('submit', function (e) {
      e.preventDefault();
      loadCoupons();
    });
  }

  categoryPills.forEach(pill => {
    pill.addEventListener('click', function (e) {
      e.preventDefault();
      activeCategory = this.dataset.categorySlug || '';
      categoryPills.forEach(p => p.classList.remove('active'));
      this.classList.add('active');
      loadCoupons();
    });
  });
}

/**
 * RESTful 即時核銷視窗觸發 (使用 data-* 屬性避免品牌名稱含單引號造成語法錯誤)
 */
let currentRedeemCouponId = null;

function openRedeemModalFromBtn(btn) {
  if (!btn) return;
  openRedeemModal(
    btn.dataset.couponId,
    btn.dataset.title,
    btn.dataset.savings,
    btn.dataset.merchant,
    btn.dataset.promoCode || '',
    btn.dataset.externalUrl || ''
  );
}

function openRedeemModal(couponId, title, savings, merchant, promoCode = '', externalUrl = '') {
  currentRedeemCouponId = couponId;
  const modalEl = document.getElementById('quickRedeemModal');
  if (!modalEl) return;

  document.getElementById('modalCouponTitle').innerText = title;
  document.getElementById('modalMerchantName').innerText = merchant;
  document.getElementById('modalSavings').innerText = 'NT$ ' + savings;

  const promoBox = document.getElementById('modalPromoCodeBox');
  const promoText = document.getElementById('modalPromoCodeText');
  const extLink = document.getElementById('modalExternalUrlLink');
  if (promoBox && promoText) {
    if (promoCode) {
      promoText.innerText = promoCode;
      promoBox.classList.remove('d-none');
    } else {
      promoBox.classList.add('d-none');
    }
  }
  if (extLink) {
    if (externalUrl) {
      extLink.href = externalUrl;
      extLink.classList.remove('d-none');
    } else {
      extLink.classList.add('d-none');
    }
  }

  // 重設狀態為初始確認畫面
  document.getElementById('redeemConfirmSection').classList.remove('d-none');
  document.getElementById('redeemSuccessSection').classList.add('d-none');
  document.getElementById('redeemErrorAlert').classList.add('d-none');

  const modal = new bootstrap.Modal(modalEl);
  modal.show();
}

function copyModalPromoCode(btn) {
  const code = document.getElementById('modalPromoCodeText')?.innerText || '';
  if (!code) return;
  navigator.clipboard?.writeText(code);
  if (btn) {
    const oldHtml = btn.innerHTML;
    btn.innerHTML = '<i class="bi bi-check2 me-1"></i>已複製';
    setTimeout(() => { btn.innerHTML = oldHtml; }, 1500);
  }
}

function copyTextValueFromBtn(btn) {
  const val = btn?.dataset?.copy || '';
  if (!val) return;
  navigator.clipboard?.writeText(val);
  const oldHtml = btn.innerHTML;
  btn.innerHTML = '<i class="bi bi-check2 me-1"></i>已複製';
  setTimeout(() => { btn.innerHTML = oldHtml; }, 1500);
}

/**
 * 即時上網同步台灣最新買一送一／速食優惠快訊
 */
async function syncLiveDeals() {
  const btn = document.getElementById('syncLiveDealsBtn');
  const grid = document.getElementById('liveDealsGrid');
  if (!btn || !grid) return;

  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>上網抓取中...';

  try {
    const res = await fetch('/api/v1/deals/sync', {
      method: 'POST',
      headers: { 'Accept': 'application/json' }
    });
    const data = await res.json();
    if (res.ok && data.deals && data.deals.length > 0) {
      grid.innerHTML = data.deals.map(d => {
        const badgeCls = d.category_tag === '飲料' ? 'bg-primary-subtle text-primary' : 'bg-danger-subtle text-danger';
        const codeBadge = d.extracted_codes
          ? `<div class="mt-auto"><span class="badge bg-warning-subtle text-warning-emphasis font-monospace">代碼：${escapeHtml(d.extracted_codes)}</span></div>`
          : '';
        return `
          <div class="col-lg-4 col-md-6">
            <a href="${escapeHtml(d.link)}" target="_blank" rel="noopener noreferrer" class="text-decoration-none">
              <div class="card border-0 rounded-4 shadow-sm p-3 h-100 bg-white">
                <div class="d-flex align-items-center justify-content-between gap-2 mb-2">
                  <span class="badge ${badgeCls} rounded-pill">${escapeHtml(d.category_tag)}</span>
                  <span class="text-muted small">${escapeHtml(d.source_name)} · ${escapeHtml(d.published_str)}</span>
                </div>
                <div class="fw-semibold text-dark small mb-2" style="line-height: 1.45;">
                  ${escapeHtml(d.title)}
                </div>
                ${codeBadge}
              </div>
            </a>
          </div>
        `;
      }).join('');
    }
  } catch (err) {
    console.error('同步即時優惠失敗:', err);
  } finally {
    btn.disabled = false;
    btn.innerHTML = '<i class="bi bi-arrow-repeat me-1"></i>立即上網同步最新情報';
  }
}

/**
 * 執行 AJAX 核銷請求並生成真實可掃描 QR Code
 */
async function executeRedeem() {
  if (!currentRedeemCouponId) return;

  const btn = document.getElementById('confirmRedeemBtn');
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>核銷處理中...';

  const errAlert = document.getElementById('redeemErrorAlert');
  errAlert.classList.add('d-none');

  try {
    const response = await fetch(`/api/v1/coupons/${currentRedeemCouponId}/redeem`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
      }
    });

    const data = await response.json();

    if (response.ok && data.success) {
      document.getElementById('redeemConfirmSection').classList.add('d-none');
      document.getElementById('redeemSuccessSection').classList.remove('d-none');

      const code = data.redemption.redemption_code;
      document.getElementById('resultRedemptionCode').innerText = code;
      document.getElementById('resultSavedAmount').innerText = data.redemption.saved_amount;
      renderQrCode('redeemQrCode', code, 152);

      // 更新導航列錢包累積金額
      const navSavingsBadge = document.getElementById('navWalletSavings');
      if (navSavingsBadge && data.wallet) {
        navSavingsBadge.innerText = `NT$ ${Math.round(data.wallet.total_savings)}`;
      }

      // 剩餘額度動態扣減
      const remainBadge = document.getElementById(`remain-qty-${currentRedeemCouponId}`);
      if (remainBadge) {
        const cur = parseInt(remainBadge.innerText, 10) || 0;
        if (cur > 0) remainBadge.innerText = cur - 1;
      }
    } else {
      errAlert.innerText = data.message || '核銷未成功，請確認限制條件。';
      errAlert.classList.remove('d-none');
    }
  } catch (err) {
    console.error(err);
    errAlert.innerText = '連線失敗或伺服器異常，請重新再試。';
    errAlert.classList.remove('d-none');
  } finally {
    btn.disabled = false;
    btn.innerHTML = '確認核銷並享受折扣';
  }
}

/**
 * 我的錢包頁面：出示憑證 QR Code 視窗
 */
function showWalletQrFromBtn(btn) {
  if (!btn) return;
  const code = btn.dataset.code || '';
  const title = btn.dataset.title || '';
  const merchant = btn.dataset.merchant || '';
  const saved = btn.dataset.saved || '0';

  const modalEl = document.getElementById('walletQrModal');
  if (!modalEl) return;

  document.getElementById('walletQrMerchant').innerText = merchant;
  document.getElementById('walletQrTitle').innerText = title;
  document.getElementById('walletQrSaved').innerText = `現省 NT$ ${saved}`;
  document.getElementById('walletQrCodeText').innerText = code;
  renderQrCode('walletQrCanvas', code, 168);

  const modal = new bootstrap.Modal(modalEl);
  modal.show();
}

/**
 * 商家儀表板：門市核銷憑證驗票
 */
async function verifyMerchantCode(event) {
  event.preventDefault();
  const input = document.getElementById('verifyCodeInput');
  const resultBox = document.getElementById('verifyCodeResult');
  const submitBtn = document.getElementById('verifyCodeBtn');
  if (!input || !resultBox) return;

  const code = input.value.trim().toUpperCase();
  if (!code) return;

  submitBtn.disabled = true;
  submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>查驗中...';

  try {
    const res = await fetch('/api/v1/merchant/verify-code', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
      },
      body: JSON.stringify({ code })
    });
    const data = await res.json();

    resultBox.classList.remove('d-none', 'alert-success', 'alert-warning', 'alert-danger');
    if (res.ok && data.success) {
      const r = data.redemption;
      resultBox.classList.add(data.already_verified ? 'alert-warning' : 'alert-success');
      resultBox.innerHTML = `
        <div class="fw-bold mb-1">${escapeHtml(data.message)}</div>
        <div class="small">
          活動：<strong>${escapeHtml(r.coupon_title)}</strong> ｜ 
          會員：<strong>${escapeHtml(r.user_name)}</strong> ｜ 
          折抵：<strong>NT$${parseInt(r.saved_amount, 10) || 0}</strong> ｜ 
          領券時間：${escapeHtml(r.redeemed_at)}
        </div>
      `;
    } else {
      resultBox.classList.add('alert-danger');
      resultBox.innerText = data.message || '驗證失敗，請確認憑證代碼。';
    }
  } catch (err) {
    resultBox.classList.remove('d-none', 'alert-success', 'alert-warning');
    resultBox.classList.add('alert-danger');
    resultBox.innerText = '網路異常，無法完成驗票。';
  } finally {
    submitBtn.disabled = false;
    submitBtn.innerHTML = '<i class="bi bi-qr-code me-1"></i>立即驗票';
  }
}
