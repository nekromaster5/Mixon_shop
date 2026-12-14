// Кнопки справа от сортировки переключают число товаров в ряд в каталоге:
// левая — 4 колонки, правая — 3. Выбор запоминается в браузере.
(function () {
    const layoutButtons = document.querySelectorAll('.layout-style[data-columns]');
    const container = document.getElementById('products-container');
    if (!layoutButtons.length || !container) return;

    const STORAGE_KEY = 'catalogueColumns';

    function apply(columns) {
        container.classList.remove('products-grid--3', 'products-grid--4');
        container.classList.add('products-grid--' + columns);
        layoutButtons.forEach(btn => {
            const active = btn.dataset.columns === String(columns);
            btn.classList.toggle('active', active);
            btn.setAttribute('aria-pressed', active ? 'true' : 'false');
        });
    }

    let saved = null;
    try {
        saved = localStorage.getItem(STORAGE_KEY);
    } catch (e) {
    }
    if (saved === '3' || saved === '4') apply(saved);

    layoutButtons.forEach(button => {
        button.addEventListener('click', () => {
            const columns = button.dataset.columns;
            apply(columns);
            try {
                localStorage.setItem(STORAGE_KEY, columns);
            } catch (e) {
            }
        });
    });
})();
