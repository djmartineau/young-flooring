(function () {
  var header = document.querySelector(".yf-header");
  var toggle = document.querySelector(".yf-nav-toggle");
  if (header && toggle) {
    toggle.addEventListener("click", function () {
      document.documentElement.style.setProperty("--yf-header-h", header.offsetHeight + "px");
      var open = header.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.textContent = open ? "Close" : "Menu";
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && header.classList.contains("is-open")) {
        header.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.textContent = "Menu";
        toggle.focus();
      }
    });
  }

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
