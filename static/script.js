// ========== AUTO DISMISS ALERTS ==========
setTimeout(() => {
    document.querySelectorAll('.alert').forEach(alert => {
        alert.style.transition = 'all 0.5s ease';
        alert.style.opacity = '0';
        alert.style.transform = 'translateX(100%)';
        setTimeout(() => alert.remove(), 500);
    });
}, 5000);

// ========== NAVBAR SCROLL EFFECT ==========
window.addEventListener('scroll', () => {
    const nav = document.querySelector('.glass-nav');
    if (nav) {
        if (window.scrollY > 50) {
            nav.style.boxShadow = '0 10px 40px rgba(0,0,0,0.1)';
        } else {
            nav.style.boxShadow = '0 5px 30px rgba(0,0,0,0.05)';
        }
    }
});

// ========== SMOOTH SCROLL ==========
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth' });
        }
    });
});

// ========== FORM SUBMIT ANIMATION ==========
document.querySelectorAll('form').forEach(form => {
    form.addEventListener('submit', function(e) {
        const btn = this.querySelector('button[type="submit"]');
        if (btn) {
            const originalText = btn.innerHTML;
            btn.innerHTML = 'Processing...';
            btn.disabled = true;

            // Re-enable button after 5 seconds if something goes wrong
            setTimeout(() => {
                btn.disabled = false;
                btn.innerHTML = originalText;
            }, 5000);
        }
    });
});

// ========== TOGGLE FORM VISIBILITY ==========
function toggleForm(formId) {
    const form = document.getElementById(formId);
    if (form) {
        if (form.style.display === 'none' || form.style.display === '') {
            form.style.display = 'block';
            form.style.animation = 'fadeInUp 0.4s ease';
        } else {
            form.style.display = 'none';
        }
    }
}

// ========== TOTAL CALCULATOR ==========
function calculateTotal() {
    const destSelect = document.getElementById('destination');
    const transSelect = document.getElementById('transport');
    const hotelSelect = document.getElementById('hotel');
    const paymentSelect = document.getElementById('payment');
    const totalDisplay = document.getElementById('totalDisplay');
    const feeInfo = document.getElementById('feeInfo');

    if (!destSelect || !transSelect || !hotelSelect || !totalDisplay) return;

    const destOption = destSelect.options[destSelect.selectedIndex];
    const transOption = transSelect.options[transSelect.selectedIndex];
    const hotelOption = hotelSelect.options[hotelSelect.selectedIndex];
    const paymentOption = paymentSelect ? paymentSelect.options[paymentSelect.selectedIndex] : null;

    const destPrice = parseInt(destOption?.dataset?.price || 0);
    const transPrice = parseInt(transOption?.dataset?.price || 0);
    const hotelPrice = parseInt(hotelOption?.dataset?.price || 0);

    let baseTotal = destPrice + transPrice + hotelPrice;
    let total = baseTotal;
    let feeText = '';

    // Apply payment method fees/discounts
    if (paymentOption) {
        const fee = parseInt(paymentOption.dataset.fee || 0);
        if (fee > 0) {
            const feeAmount = Math.floor(baseTotal * fee / 100);
            total = baseTotal + feeAmount;
            feeText = `+${fee}% fee (Rs ${feeAmount.toLocaleString()})`;
        } else if (fee < 0) {
            const discountAmount = Math.floor(baseTotal * Math.abs(fee) / 100);
            total = baseTotal - discountAmount;
            feeText = `${fee}% discount (Rs ${discountAmount.toLocaleString()} saved)`;
        } else {
            feeText = 'No additional charges';
        }
    }

    totalDisplay.textContent = 'Rs ' + total.toLocaleString();

    if (feeInfo) {
        feeInfo.textContent = feeText;
    }

    // Animation
    totalDisplay.style.transform = 'scale(1.2)';
    setTimeout(() => {
        totalDisplay.style.transform = 'scale(1)';
    }, 200);
}

// ========== COUNTER ANIMATION ==========
function animateCounter(element, target) {
    let current = 0;
    const increment = target / 50;
    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            element.textContent = target.toLocaleString();
            clearInterval(timer);
        } else {
            element.textContent = Math.floor(current).toLocaleString();
        }
    }, 30);
}

// ========== CONFIRM DIALOG ==========
function confirmAction(message) {
    return confirm(message || 'Are you sure?');
}

// ========== INITIALIZE ==========
document.addEventListener('DOMContentLoaded', () => {
    console.log('Travel Planner Ready!');

    // Calculate total on page load for booking form
    calculateTotal();

    // Animate counters
    document.querySelectorAll('.counter').forEach(counter => {
        const target = parseInt(counter.dataset.target);
        if (target && !isNaN(target)) {
            animateCounter(counter, target);
        }
    });

    // Add active class to current nav link
    const currentPath = window.location.pathname;
    document.querySelectorAll('.nav-link').forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });
});
// ========== VIRTUAL FITTING ROOM (home page) ==========
// Live selection state: destination / transport / hotel.
const FIT_STORAGE_KEY = 'tp_fit';
let fitState = { destination: null, transport: null, hotel: null };

function loadFitState() {
    try {
        const saved = JSON.parse(sessionStorage.getItem(FIT_STORAGE_KEY) || 'null');
        if (saved) fitState = saved;
    } catch (e) { /* ignore corrupt storage */ }
}

function saveFitState() {
    try { sessionStorage.setItem(FIT_STORAGE_KEY, JSON.stringify(fitState)); } catch (e) { /* ignore */ }
}

function fitMoney(n) {
    return 'Rs ' + Number(n || 0).toLocaleString();
}

// Clicking a floating card selects that option live.
function selectFit(card) {
    if (!card) return;
    const kind = card.dataset.kind;
    const item = {
        id: card.dataset.id,
        name: card.dataset.name,
        price: parseInt(card.dataset.price || 0, 10)
    };
    fitState[kind] = item;
    // Mark only this card selected within its kind.
    document.querySelectorAll('.fit-card[data-kind="' + kind + '"]').forEach(c => {
        c.classList.toggle('fit-selected', c === card);
    });
    saveFitState();
    updateFitBar();
}

// Stage "Select" button: select the matching floating card.
function selectFitCard(id, kind, name, price) {
    const card = document.querySelector('.fit-card[data-kind="' + kind + '"][data-id="' + id + '"]');
    if (card) {
        selectFit(card);
        card.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    } else {
        fitState[kind] = { id: String(id), name: name, price: parseInt(price || 0, 10) };
        saveFitState();
        updateFitBar();
    }
}

// Category pills: filter/highlight matching cards live.
function setFitCategory(cat, btn) {
    document.querySelectorAll('.fit-pill').forEach(p => p.classList.remove('active'));
    if (btn) btn.classList.add('active');
    document.querySelectorAll('.fit-card').forEach(card => {
        const match = cat === 'all' || card.dataset.fitCategory === cat;
        card.classList.toggle('fit-dim', !match);
        card.classList.toggle('fit-highlight', cat !== 'all' && match);
    });
}

// Bottom bar: live selection summary + total + booking link.
function updateFitBar() {
    const bar = document.getElementById('fitBar');
    if (!bar) return;
    const destEl = document.getElementById('fitBarDest');
    const transEl = document.getElementById('fitBarTrans');
    const hotelEl = document.getElementById('fitBarHotel');
    const totalEl = document.getElementById('fitBarTotal');
    const bookBtn = document.getElementById('fitBookBtn');

    let total = 0;
    const setItem = (el, item, placeholder) => {
        const label = el.querySelector('span');
        if (item) {
            label.textContent = item.name + ' — ' + fitMoney(item.price);
            el.classList.add('fit-filled');
            total += item.price;
        } else {
            label.textContent = placeholder;
            el.classList.remove('fit-filled');
        }
    };
    setItem(destEl, fitState.destination, 'Pick a place');
    setItem(transEl, fitState.transport, 'Pick transport');
    setItem(hotelEl, fitState.hotel, 'Pick a hotel');
    totalEl.textContent = fitMoney(total);

    // Booking link carries the selection to the booking form.
    const params = new URLSearchParams();
    if (fitState.destination) params.set('destination', fitState.destination.id);
    if (fitState.transport) params.set('transport', fitState.transport.id);
    if (fitState.hotel) params.set('hotel', fitState.hotel.id);
    const qs = params.toString();
    bookBtn.href = '/user/book' + (qs ? '?' + qs : '');
}

// Restore a previous selection on the home fitting room.
function restoreFitSelection() {
    loadFitState();
    ['destination', 'transport', 'hotel'].forEach(kind => {
        const item = fitState[kind];
        if (item) {
            const card = document.querySelector('.fit-card[data-kind="' + kind + '"][data-id="' + item.id + '"]');
            if (card) card.classList.add('fit-selected');
        }
    });
    updateFitBar();
}

// Booking form: pre-fill selects from the fitting-room selection
// when the server did not already pre-select via query params.
function restoreFitToForm() {
    const destSelect = document.getElementById('destination');
    if (!destSelect) return;
    loadFitState();
    const apply = (selectId, item) => {
        const sel = document.getElementById(selectId);
        if (sel && item && !sel.value) {
            const opt = sel.querySelector('option[value="' + item.id + '"]');
            if (opt) sel.value = item.id;
        }
    };
    apply('destination', fitState.destination);
    apply('transport', fitState.transport);
    apply('hotel', fitState.hotel);
}

document.addEventListener('DOMContentLoaded', () => {
    restoreFitToForm();
    restoreFitSelection();
    // Re-run the total now that any restored selection is in the selects
    // (the earlier listener calculates before this restore runs).
    calculateTotal();
});
