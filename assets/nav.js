(function () {
  var root = document.documentElement;
  var body = document.body;
  var header = document.querySelector(".yf-header");
  var toggle = document.querySelector(".yf-nav-toggle");
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (header) {
    var onScroll = function () {
      header.classList.toggle("is-scrolled", window.scrollY > 24);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  if (header && toggle) {
    var setOpen = function (open) {
      root.style.setProperty("--yf-header-h", header.getBoundingClientRect().bottom + "px");
      header.classList.toggle("is-open", open);
      body.classList.toggle("is-locked", open);
      body.style.overflow = open ? "hidden" : "";
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.lastChild.textContent = open ? "Close" : "Menu";
    };
    toggle.addEventListener("click", function () {
      setOpen(!header.classList.contains("is-open"));
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && header.classList.contains("is-open")) {
        setOpen(false);
        toggle.focus();
      }
    });
    window.addEventListener("resize", function () {
      if (window.innerWidth > 1040 && header.classList.contains("is-open")) setOpen(false);
    });
  }

  // Scroll reveal. Grids stagger their children so a row comes in left to right.
  if ("IntersectionObserver" in window && !reduce) {
    var groups = ".yf-shots, .yf-cards, .yf-steps, .yf-states, .yf-ba-grid, .yf-gallery, .yf-split, .yf-photos, .yf-facts-static, .yf-uses, .yf-swatches";
    var singles = ".yf-head, .yf-section > .yf-kicker, .yf-section > h2, .yf-section > .yf-lead, .yf-section > p, .yf-cta, .yf-banner, .yf-table-wrap, .yf-faq, .yf-twocol > *, .yf-pagehead > *, .yf-contact > *, .yf-quote";
    var items = [];
    document.querySelectorAll(groups).forEach(function (group) {
      Array.prototype.forEach.call(group.children, function (child, i) {
        child.style.setProperty("--d", Math.min(i % 4, 3) * 90 + "ms");
        items.push(child);
      });
    });
    document.querySelectorAll(singles).forEach(function (el) {
      if (items.indexOf(el) < 0) items.push(el);
    });
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-in");
          observer.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    items.forEach(function (el) {
      var box = el.getBoundingClientRect();
      if (box.top < window.innerHeight * 0.92) return;
      el.classList.add("yf-reveal");
      observer.observe(el);
    });
    root.classList.add("yf-js");
  }

  document.querySelectorAll(".yf-ba-frame").forEach(function (frame) {
    var range = frame.querySelector(".yf-ba-range");
    if (!range) return;
    var set = function () { frame.style.setProperty("--pos", range.value + "%"); };
    range.addEventListener("input", set);
    set();
  });

  var quote = document.querySelector(".yf-quote");
  if (quote) {
    var rate = quote.querySelector("[name='Coating']");
    var size = quote.querySelector("[name='Square feet']");
    var out = quote.querySelector("[data-estimate]");
    var hidden = quote.querySelector("[name='Starting estimate']");
    var money = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });
    var update = function () {
      var chosen = rate.options[rate.selectedIndex];
      var each = chosen ? parseFloat(chosen.getAttribute("data-rate")) : NaN;
      var sqft = parseFloat(size.value);
      var text = "Enter a coating and a floor size.";
      if (each > 0 && sqft > 0) {
        text = money.format(sqft * each);
      }
      if (out) out.textContent = text;
      if (hidden) hidden.value = text;
    };
    rate.addEventListener("change", update);
    size.addEventListener("input", update);
    quote.addEventListener("submit", update);
  }

  var form = document.querySelector(".yf-form");
  if (!form || form.classList.contains("yf-quote")) return;
  form.addEventListener("submit", function (event) {
    event.preventDefault();
    if (form.company_website && form.company_website.value) return;
    var data = new FormData(form);
    var lines = [];
    data.forEach(function (value, key) {
      if (key === "company_website") return;
      lines.push(key.replace(/_/g, " ") + ": " + String(value).trim());
    });
    var url = "mailto:clay@youngfloorings.com?subject=" +
      encodeURIComponent("Walkthrough request — Young Flooring") +
      "&body=" + encodeURIComponent(lines.join("\n"));
    var status = form.querySelector(".yf-form-status");
    if (status) status.hidden = false;
    window.location.href = url;
  });
})();
