const WINDOW_ID = "win_" + Math.random().toString(36).slice(2);
const EDIT_LOCK_KEY = "shoe_store_edit_lock";

const state = {
  user: null,
  lookups: null,
  products: [],
  editingProductId: null,
  uploadedPhotoData: null,
  isFormOpen: false,
};

const els = {
  header: document.getElementById("app-header"),
  pageHeading: document.getElementById("page-heading"),
  roleSubtitle: document.getElementById("role-subtitle"),
  userFullname: document.getElementById("user-fullname"),
  btnLogout: document.getElementById("btn-logout"),

  screenLogin: document.getElementById("screen-login"),
  loginForm: document.getElementById("login-form"),
  inputLogin: document.getElementById("input-login"),
  inputPassword: document.getElementById("input-password"),
  btnGuest: document.getElementById("btn-guest"),

  screenCatalog: document.getElementById("screen-catalog"),
  controlsBar: document.getElementById("controls-bar"),
  inputSearch: document.getElementById("input-search"),
  selectSupplier: document.getElementById("select-supplier"),
  selectSort: document.getElementById("select-sort"),
  adminToolbar: document.getElementById("admin-toolbar"),
  adminEditHint: document.getElementById("admin-edit-hint"),
  btnAddProduct: document.getElementById("btn-add-product"),
  productsCounter: document.getElementById("products-counter"),
  productsList: document.getElementById("products-list"),

  screenForm: document.getElementById("screen-product-form"),
  btnBack: document.getElementById("btn-back"),
  formTitle: document.getElementById("form-title"),
  productForm: document.getElementById("product-form"),
  fieldIdGroup: document.getElementById("field-id-group"),
  formProductId: document.getElementById("form-product-id"),
  formPhotoPreview: document.getElementById("form-photo-preview"),
  inputPhoto: document.getElementById("input-photo"),
  formArticle: document.getElementById("form-article"),
  formName: document.getElementById("form-name"),
  formCategory: document.getElementById("form-category"),
  formManufacturer: document.getElementById("form-manufacturer"),
  formSupplier: document.getElementById("form-supplier"),
  formUnit: document.getElementById("form-unit"),
  formPrice: document.getElementById("form-price"),
  formStock: document.getElementById("form-stock"),
  formDiscount: document.getElementById("form-discount"),
  formDescription: document.getElementById("form-description"),
  btnDeleteProduct: document.getElementById("btn-delete-product"),
  btnCancelForm: document.getElementById("btn-cancel-form"),

  modalOverlay: document.getElementById("modal-overlay"),
  modalIcon: document.getElementById("modal-icon"),
  modalTitle: document.getElementById("modal-title"),
  modalMessage: document.getElementById("modal-message"),
  modalOk: document.getElementById("modal-ok"),
  modalCancel: document.getElementById("modal-cancel"),
};

function showModal(type, title, message, isConfirm = false) {
  return new Promise((resolve) => {
    const symbols = { error: "X", warning: "!", info: "i" };
    els.modalIcon.className = `modal-icon ${type}`;
    els.modalIcon.textContent = symbols[type] || "i";
    els.modalTitle.textContent = title;
    els.modalMessage.textContent = message;
    els.modalCancel.classList.toggle("hidden", !isConfirm);
    els.modalOk.textContent = isConfirm ? "Подтвердить" : "Понятно";
    els.modalOverlay.classList.remove("hidden");

    const cleanup = (result) => {
      els.modalOverlay.classList.add("hidden");
      els.modalOk.onclick = null;
      els.modalCancel.onclick = null;
      resolve(result);
    };

    els.modalOk.onclick = () => cleanup(true);
    els.modalCancel.onclick = () => cleanup(false);
  });
}

async function apiRequest(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.error || "Произошла ошибка при обращении к серверу.");
  }
  return data;
}

function setScreen(screenName) {
  els.screenLogin.classList.add("hidden");
  els.screenCatalog.classList.add("hidden");
  els.screenForm.classList.add("hidden");

  if (screenName === "login") {
    els.header.classList.add("hidden");
    els.screenLogin.classList.remove("hidden");
    document.title = 'ООО "Обувь" - Авторизация';
  } else if (screenName === "catalog") {
    els.header.classList.remove("hidden");
    els.screenCatalog.classList.remove("hidden");
    const roleLabel = state.user ? state.user.role_name : "Гость";
    els.pageHeading.textContent = 'Каталог товаров - ООО "Обувь"';
    els.roleSubtitle.textContent = `Роль: ${roleLabel}`;
    document.title = `ООО "Обувь" - Каталог товаров (${roleLabel})`;
  } else if (screenName === "form") {
    els.header.classList.remove("hidden");
    els.screenForm.classList.remove("hidden");
    const titleText = state.editingProductId ? "Редактирование товара" : "Добавление товара";
    els.pageHeading.textContent = `${titleText} - ООО "Обувь"`;
    document.title = `ООО "Обувь" - ${titleText}`;
  }
}

async function loadLookups() {
  const data = await apiRequest("/api/lookups");
  state.lookups = data;

  // Фильтр поставщиков (первый элемент - "Все поставщики")
  els.selectSupplier.innerHTML = '<option value="all">Все поставщики</option>';
  data.suppliers.forEach((sup) => {
    const opt = document.createElement("option");
    opt.value = sup.supplier_id;
    opt.textContent = sup.supplier_name;
    els.selectSupplier.appendChild(opt);
  });

  fillSelect(els.formCategory, data.categories, "category_id", "category_name");
  fillSelect(els.formManufacturer, data.manufacturers, "manufacturer_id", "manufacturer_name");
  fillSelect(els.formSupplier, data.suppliers, "supplier_id", "supplier_name");
  fillSelect(els.formUnit, data.units, "unit_id", "unit_name");
}

function fillSelect(selectEl, items, idKey, nameKey) {
  selectEl.innerHTML = "";
  items.forEach((item) => {
    const opt = document.createElement("option");
    opt.value = item[idKey];
    opt.textContent = item[nameKey];
    selectEl.appendChild(opt);
  });
}

async function enterCatalog(user) {
  state.user = user;
  els.userFullname.textContent = user.full_name;
  const isGuest = user.role_name === "Гость";
  const isAdmin = user.role_name === "Администратор";

  els.controlsBar.classList.toggle("hidden", isGuest);
  els.adminToolbar.classList.toggle("hidden", !isAdmin);
  els.adminEditHint.classList.toggle("hidden", !isAdmin);

  els.inputSearch.value = "";
  els.selectSupplier.value = "all";
  els.selectSort.value = "";

  if (!state.lookups) {
    await loadLookups();
  }
  setScreen("catalog");
  await loadProducts();
}

async function loadProducts() {
  const params = new URLSearchParams();
  if (state.user && state.user.role_name !== "Гость") {
    if (els.inputSearch.value.trim()) {
      params.set("q", els.inputSearch.value.trim());
    }
    if (els.selectSupplier.value && els.selectSupplier.value !== "all") {
      params.set("supplier_id", els.selectSupplier.value);
    }
    if (els.selectSort.value) {
      params.set("sort_stock", els.selectSort.value);
    }
  }
  const qs = params.toString() ? `?${params.toString()}` : "";
  const data = await apiRequest(`/api/products${qs}`);
  state.products = data.products || [];
  renderProducts();
}

function formatPrice(value) {
  return Number(value).toFixed(2) + " руб.";
}

function renderProducts() {
  const isAdmin = state.user && state.user.role_name === "Администратор";
  els.productsCounter.textContent = `Найдено товаров: ${state.products.length}`;
  els.productsList.innerHTML = "";

  if (state.products.length === 0) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = "По заданным условиям товары не найдены.";
    els.productsList.appendChild(empty);
    return;
  }

  state.products.forEach((item) => {
    const card = document.createElement("article");
    card.className = "product-card";
    if (isAdmin) {
      card.classList.add("clickable");
    }

    // Приоритет подсветки: нет на складе -> голубой; скидка > 15% -> #2E8B57
    if (Number(item.stock_quantity) === 0) {
      card.classList.add("out-of-stock");
    } else if (Number(item.discount) > 15) {
      card.classList.add("high-discount");
    }

    const priceHtml =
      Number(item.discount) > 0
        ? `<span class="price-old">${formatPrice(item.price)}</span><span class="price-final">${formatPrice(item.final_price)}</span>`
        : `<span class="price-final">${formatPrice(item.price)}</span>`;

    card.innerHTML = `
      <div class="card-photo-cell">
        <img src="${item.display_photo}" alt="${escapeHtml(item.product_name)}">
      </div>
      <div class="card-info-cell">
        <div class="card-heading">${escapeHtml(item.category_name)} | ${escapeHtml(item.product_name)}</div>
        <div class="card-field">Описание товара: ${escapeHtml(item.description || "-")}</div>
        <div class="card-field">Производитель: ${escapeHtml(item.manufacturer_name)}</div>
        <div class="card-field">Поставщик: ${escapeHtml(item.supplier_name)}</div>
        <div class="card-field">Цена: ${priceHtml}</div>
        <div class="card-field">Единица измерения: ${escapeHtml(item.unit_name)}</div>
        <div class="card-field">Количество на складе: ${item.stock_quantity}</div>
      </div>
      <div class="card-discount-cell">
        <div class="discount-label">Действующая<br>скидка</div>
        <div class="discount-value">${item.discount}%</div>
      </div>
    `;

    if (isAdmin) {
      card.addEventListener("click", () => openProductForm(item.product_id));
    }

    els.productsList.appendChild(card);
  });
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

async function acquireEditLock(productId) {
  const localLock = localStorage.getItem(EDIT_LOCK_KEY);
  if (localLock && localLock !== WINDOW_ID) {
    await showModal(
      "warning",
      "Окно редактирования уже открыто",
      "Одновременное редактирование нескольких товаров запрещено. Закройте другое окно редактирования и повторите попытку."
    );
    return false;
  }
  try {
    await apiRequest("/api/edit-lock/acquire", {
      method: "POST",
      body: JSON.stringify({ window_id: WINDOW_ID, product_id: productId }),
    });
    localStorage.setItem(EDIT_LOCK_KEY, WINDOW_ID);
    return true;
  } catch (err) {
    await showModal("warning", "Редактирование заблокировано", err.message);
    return false;
  }
}

async function releaseEditLock() {
  if (localStorage.getItem(EDIT_LOCK_KEY) === WINDOW_ID) {
    localStorage.removeItem(EDIT_LOCK_KEY);
  }
  try {
    await apiRequest("/api/edit-lock/release", {
      method: "POST",
      body: JSON.stringify({ window_id: WINDOW_ID }),
    });
  } catch (_) {
    // Игнорируем сетевую ошибку при закрытии
  }
}

async function openProductForm(productId = null) {
  if (state.isFormOpen) {
    await showModal(
      "warning",
      "Окно уже открыто",
      "Форма добавления/редактирования товара уже открыта. Завершите текущее редактирование."
    );
    return;
  }

  const locked = await acquireEditLock(productId);
  if (!locked) {
    return;
  }

  state.isFormOpen = true;
  state.editingProductId = productId;
  state.uploadedPhotoData = null;
  els.inputPhoto.value = "";

  if (productId === null) {
    els.formTitle.textContent = "Добавление нового товара";
    els.fieldIdGroup.classList.add("hidden");
    els.btnDeleteProduct.classList.add("hidden");
    els.productForm.reset();
    els.formDiscount.value = 0;
    els.formPhotoPreview.src = "/static/images/picture.png";
  } else {
    try {
      const data = await apiRequest(`/api/products/${productId}`);
      const item = data.product;
      els.formTitle.textContent = `Редактирование товара: ${item.product_name}`;
      els.fieldIdGroup.classList.remove("hidden");
      els.btnDeleteProduct.classList.remove("hidden");
      els.formProductId.value = item.product_id;
      els.formArticle.value = item.article;
      els.formName.value = item.product_name;
      els.formCategory.value = item.category_id;
      els.formManufacturer.value = item.manufacturer_id;
      els.formSupplier.value = item.supplier_id;
      els.formUnit.value = item.unit_id;
      els.formPrice.value = item.price;
      els.formStock.value = item.stock_quantity;
      els.formDiscount.value = item.discount;
      els.formDescription.value = item.description || "";
      els.formPhotoPreview.src = item.display_photo;
    } catch (err) {
      state.isFormOpen = false;
      await releaseEditLock();
      await showModal("error", "Ошибка загрузки товара", err.message);
      return;
    }
  }

  setScreen("form");
}

async function closeProductForm() {
  state.isFormOpen = false;
  state.editingProductId = null;
  state.uploadedPhotoData = null;
  await releaseEditLock();
  setScreen("catalog");
  await loadProducts();
}

/**
 * Масштабирование загруженного изображения до ограничения 300x200 пикселей.
 */
function resizeImageTo300x200(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const img = new Image();
      img.onload = () => {
        const maxW = 300;
        const maxH = 200;
        const ratio = Math.min(maxW / img.width, maxH / img.height, 1);
        const targetW = Math.round(img.width * ratio);
        const targetH = Math.round(img.height * ratio);
        const canvas = document.createElement("canvas");
        canvas.width = targetW;
        canvas.height = targetH;
        const ctx = canvas.getContext("2d");
        ctx.drawImage(img, 0, 0, targetW, targetH);
        resolve(canvas.toDataURL("image/jpeg", 0.88));
      };
      img.onerror = () => reject(new Error("Выбранный файл не является корректным изображением."));
      img.src = reader.result;
    };
    reader.onerror = () => reject(new Error("Не удалось прочитать файл изображения."));
    reader.readAsDataURL(file);
  });
}

// Обработчики событий
els.loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    const data = await apiRequest("/api/login", {
      method: "POST",
      body: JSON.stringify({
        login: els.inputLogin.value,
        password: els.inputPassword.value,
      }),
    });
    await enterCatalog(data.user);
  } catch (err) {
    await showModal("error", "Ошибка авторизации", err.message);
  }
});

els.btnGuest.addEventListener("click", async () => {
  try {
    const data = await apiRequest("/api/guest", { method: "POST", body: "{}" });
    await enterCatalog(data.user);
  } catch (err) {
    await showModal("error", "Ошибка входа", err.message);
  }
});

els.btnLogout.addEventListener("click", async () => {
  if (state.isFormOpen) {
    await releaseEditLock();
    state.isFormOpen = false;
  }
  await apiRequest("/api/logout", { method: "POST", body: "{}" }).catch(() => {});
  state.user = null;
  els.inputLogin.value = "";
  els.inputPassword.value = "";
  setScreen("login");
});

// Живой поиск, фильтрация и сортировка в реальном времени
els.inputSearch.addEventListener("input", () => loadProducts());
els.selectSupplier.addEventListener("change", () => loadProducts());
els.selectSort.addEventListener("change", () => loadProducts());

els.btnAddProduct.addEventListener("click", () => openProductForm(null));
els.btnBack.addEventListener("click", () => closeProductForm());
els.btnCancelForm.addEventListener("click", () => closeProductForm());

els.inputPhoto.addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) {
    return;
  }
  try {
    const resizedDataUrl = await resizeImageTo300x200(file);
    state.uploadedPhotoData = resizedDataUrl;
    els.formPhotoPreview.src = resizedDataUrl;
  } catch (err) {
    await showModal("error", "Ошибка загрузки изображения", err.message);
  }
});

els.productForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const priceVal = Number(els.formPrice.value);
  const stockVal = Number(els.formStock.value);
  const discountVal = Number(els.formDiscount.value);

  if (!els.formArticle.value.trim() || !els.formName.value.trim()) {
    await showModal(
      "error",
      "Не заполнены обязательные поля",
      'Поля "Артикул" и "Наименование товара" обязательны для заполнения. Укажите значения и повторите сохранение.'
    );
    return;
  }
  if (Number.isNaN(priceVal) || priceVal < 0) {
    await showModal(
      "error",
      "Некорректная цена",
      "Цена товара не может быть отрицательной. Введите число >= 0 (допускаются сотые доли)."
    );
    return;
  }
  if (Number.isNaN(stockVal) || stockVal < 0 || !Number.isInteger(stockVal)) {
    await showModal(
      "error",
      "Некорректное количество",
      "Количество товара на складе должно быть целым неотрицательным числом."
    );
    return;
  }
  if (Number.isNaN(discountVal) || discountVal < 0 || discountVal > 100) {
    await showModal(
      "error",
      "Некорректная скидка",
      "Размер скидки должен находиться в диапазоне от 0 до 100%."
    );
    return;
  }

  const payload = {
    article: els.formArticle.value.trim(),
    product_name: els.formName.value.trim(),
    category_id: Number(els.formCategory.value),
    manufacturer_id: Number(els.formManufacturer.value),
    supplier_id: Number(els.formSupplier.value),
    unit_id: Number(els.formUnit.value),
    price: priceVal,
    stock_quantity: stockVal,
    discount: discountVal,
    description: els.formDescription.value.trim(),
  };
  if (state.uploadedPhotoData) {
    payload.photo_data = state.uploadedPhotoData;
  }

  try {
    if (state.editingProductId === null) {
      await apiRequest("/api/products", { method: "POST", body: JSON.stringify(payload) });
      await showModal("info", "Товар добавлен", "Новый товар успешно сохранён в базе данных.");
    } else {
      await apiRequest(`/api/products/${state.editingProductId}`, {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      await showModal("info", "Изменения сохранены", "Данные товара успешно обновлены.");
    }
    await closeProductForm();
  } catch (err) {
    await showModal("error", "Ошибка сохранения товара", err.message);
  }
});

els.btnDeleteProduct.addEventListener("click", async () => {
  if (state.editingProductId === null) {
    return;
  }
  const confirmed = await showModal(
    "warning",
    "Подтверждение удаления",
    "Вы действительно хотите безвозвратно удалить выбранный товар из базы данных? Это действие нельзя отменить.",
    true
  );
  if (!confirmed) {
    return;
  }
  try {
    await apiRequest(`/api/products/${state.editingProductId}`, { method: "DELETE" });
    await showModal("info", "Товар удалён", "Товар успешно удалён из базы данных.");
    await closeProductForm();
  } catch (err) {
    await showModal("error", "Удаление запрещено", err.message);
  }
});

window.addEventListener("beforeunload", () => {
  if (state.isFormOpen) {
    localStorage.removeItem(EDIT_LOCK_KEY);
    navigator.sendBeacon("/api/edit-lock/release", JSON.stringify({ window_id: WINDOW_ID }));
  }
});

// Инициализация при загрузке страницы
(async function init() {
  try {
    const data = await apiRequest("/api/session");
    if (data.user) {
      await enterCatalog(data.user);
    } else {
      setScreen("login");
    }
  } catch (_) {
    setScreen("login");
  }
})();
