/* Casa da Borracha — interações */
(function () {
  "use strict";
  var WHATS = window.CDB_WHATS || "5521972545852";
  var KEY = "cdb-orcamento";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var norm = function (s) { return (s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim(); };

  /* ---------- menu mobile ---------- */
  var menuBtn = $(".menu-btn"), menu = $("#menu");
  if (menuBtn && menu) {
    menuBtn.addEventListener("click", function () {
      var open = menu.classList.toggle("is-open");
      menuBtn.setAttribute("aria-expanded", open);
    });
    $$("a", menu).forEach(function (a) { a.addEventListener("click", function () { menu.classList.remove("is-open"); menuBtn.setAttribute("aria-expanded", "false"); }); });
  }

  /* ---------- lista de orçamento ---------- */
  var list = [];
  try { list = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { list = []; }
  var save = function () { try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (e) {} };
  var find = function (nome) { for (var i = 0; i < list.length; i++) if (list[i].nome === nome) return i; return -1; };

  var fab = $("#fab"), drawer = $("#drawer"), dl = $("#drawer-list"), count = $("#fab-count"), send = $("#drawer-send");

  function waUrl(msg) { return "https://wa.me/" + WHATS + "?text=" + encodeURIComponent(msg); }

  function render() {
    var total = list.reduce(function (a, it) { return a + it.qtd; }, 0);
    if (count) count.textContent = total;
    if (fab) {
      fab.classList.toggle("has-items", list.length > 0);
      fab.setAttribute("aria-label", list.length ? "Abrir meu orçamento (" + list.length + " itens)" : "Falar no WhatsApp");
    }
    $$("[data-add]").forEach(function (b) {
      var on = find(b.getAttribute("data-add")) > -1;
      b.classList.toggle("is-on", on);
      b.setAttribute("aria-pressed", on);
      var span = b.querySelector("span");
      if (span) span.textContent = on ? "Na lista ✓" : "Orçamento";
    });
    if (!drawer) return;
    drawer.classList.toggle("is-empty", list.length === 0);
    dl.innerHTML = "";
    list.forEach(function (it, i) {
      var li = document.createElement("li");
      li.innerHTML = (it.img ? '<img alt="" src="' + it.img + '">' : "") +
        '<span class="dl-name"></span>' +
        '<span class="qty"><button type="button" data-q="-1" aria-label="Diminuir">−</button><span>' + it.qtd + '</span><button type="button" data-q="1" aria-label="Aumentar">+</button></span>';
      li.querySelector(".dl-name").textContent = it.nome;
      $$("[data-q]", li).forEach(function (b) {
        b.addEventListener("click", function () {
          it.qtd += +b.getAttribute("data-q");
          if (it.qtd < 1) list.splice(i, 1);
          save(); render();
        });
      });
      dl.appendChild(li);
    });
    var msg = "Olá! Vim pelo site da Casa da Borracha e gostaria de um orçamento:\n\n" +
      list.map(function (it) { return "• " + it.qtd + "x " + it.nome; }).join("\n") +
      "\n\nAguardo retorno. Obrigado!";
    if (send) send.href = waUrl(msg);
  }

  document.addEventListener("click", function (ev) {
    var b = ev.target.closest("[data-add]");
    if (!b) return;
    var nome = b.getAttribute("data-add"), i = find(nome);
    if (i > -1) list.splice(i, 1);
    else {
      var card = b.closest(".card"), img = card && card.querySelector("img");
      list.push({ nome: nome, qtd: 1, img: img ? img.getAttribute("src") : "" });
      if (fab) { fab.classList.remove("bump"); void fab.offsetWidth; fab.classList.add("bump"); }
    }
    save(); render();
  });

  function openDrawer() { drawer.hidden = false; document.body.classList.add("no-scroll"); var c = $("[data-close].icon-btn", drawer); if (c) c.focus(); }
  function closeDrawer() { drawer.hidden = true; document.body.classList.remove("no-scroll"); if (fab) fab.focus(); }

  if (fab) fab.addEventListener("click", function () {
    if (list.length) openDrawer();
    else window.open(waUrl("Olá! Vim pelo site e gostaria de um orçamento."), "_blank", "noopener");
  });
  if (drawer) {
    $$("[data-close]", drawer).forEach(function (el) { el.addEventListener("click", closeDrawer); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !drawer.hidden) closeDrawer(); });
    var clr = $("#drawer-clear");
    if (clr) clr.addEventListener("click", function () { if (confirm("Limpar toda a lista de orçamento?")) { list = []; save(); render(); } });
  }
  window.addEventListener("storage", function (e) { if (e.key === KEY) { try { list = JSON.parse(e.newValue) || []; } catch (x) { list = []; } render(); } });
  render();

  /* ---------- busca no catálogo ---------- */
  var q = $("#q");
  if (q) {
    var cards = $$(".card[data-busca]"), secs = $$("[data-cat]"), cnt = $("#count"), empty = $("#empty"), emptyWa = $("#empty-wa");
    var filter = function () {
      var terms = norm(q.value).split(/\s+/).filter(Boolean);
      // tolera plural simples: "botas" encontra "bota"
      terms = terms.map(function (t) { return t.length > 3 && /s$/.test(t) ? t.slice(0, -1) : t; });
      var n = 0;
      cards.forEach(function (c) {
        var txt = c.getAttribute("data-busca");
        var ok = terms.every(function (t) { return txt.indexOf(t) > -1; });
        c.hidden = !ok; if (ok) n++;
      });
      secs.forEach(function (s) { s.hidden = !$$(".card", s).some(function (c) { return !c.hidden; }); });
      if (cnt) cnt.textContent = n + (n === 1 ? " produto" : " produtos");
      if (empty) empty.hidden = n > 0;
      if (emptyWa) emptyWa.href = waUrl("Olá! Vim pelo site e não encontrei um produto. Vocês têm “" + q.value.trim() + "”?");
    };
    var params = new URLSearchParams(location.search);
    if (params.get("q")) q.value = params.get("q");
    q.addEventListener("input", filter);
    if (q.value) filter();
  }
})();
