// Cloudflare Turnstile site key (public). Leave empty to switch the spam check off.
// The Worker enforces it only when the secret TURNSTILE_SECRET_KEY is also set.
const TURNSTILE_SITEKEY = "";
const PHONE = "214-734-9950";

const $ = (s, root = document) => root.querySelector(s);
const $$ = (s, root = document) => [...root.querySelectorAll(s)];

// Mobile menu
const menu = $(".menu"), nav = $("#nav");
if (menu) {
  const set = (open) => { nav.classList.toggle("open", open); menu.setAttribute("aria-expanded", open); menu.textContent = open ? "Close" : "Menu"; };
  menu.addEventListener("click", () => set(!nav.classList.contains("open")));
  nav.addEventListener("click", (e) => { if (e.target.closest("a")) set(false); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && nav.classList.contains("open")) { set(false); menu.focus(); } });
}

// Contract example: switch between the payer's version and the marked-up one
$$("[data-redline]").forEach((btn) => {
  const paper = $(".contract", btn.closest("section"));
  btn.addEventListener("click", () => {
    const sent = paper.classList.toggle("as-sent");
    btn.textContent = sent ? "Show our markup" : "Show it as the payer sent it";
  });
});

// Forms
$$("form[data-lead]").forEach((form) => {
  const role = $("[name=role]", form);
  const showFor = () => $$("[data-for]", form).forEach((el) => {
    const on = el.dataset.for.split("|").includes(role.value);
    el.hidden = !on;
    $$("input,select", el).forEach((i) => (i.disabled = !on));
  });
  if (role) { role.addEventListener("change", showFor); showFor(); }

  let widget = null;
  if (TURNSTILE_SITEKEY) form.addEventListener("focusin", () => {
    const box = document.createElement("div"); box.className = "full";
    $("button[type=submit]", form).before(box);
    const s = document.createElement("script");
    s.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
    s.onload = () => { widget = window.turnstile.render(box, { sitekey: TURNSTILE_SITEKEY, appearance: "interaction-only" }); };
    document.head.append(s);
  }, { once: true });

  const problem = (input) => {
    if (input.validity.valueMissing) return input.dataset.need || "Please fill this in.";
    if (input.validity.typeMismatch) return "Enter an email address like name@practice.com.";
    return "";
  };
  const check = (input) => {
    const msg = problem(input), id = input.id + "-err";
    let p = document.getElementById(id);
    if (msg && !p) { p = document.createElement("p"); p.className = "err"; p.id = id; input.after(p); }
    if (p) { if (msg) p.textContent = msg; else p.remove(); }
    input.setAttribute("aria-invalid", !!msg);
    if (msg) input.setAttribute("aria-describedby", id); else input.removeAttribute("aria-describedby");
    return !msg;
  };
  // On "input", not "change": clearing an error on blur would move the page under the next click.
  form.addEventListener("input", (e) => { if (e.target.getAttribute("aria-invalid") === "true" && e.target.validity.valid) check(e.target); });

  const status = $(".status", form), btn = $("button[type=submit]", form);
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const bad = $$("input,select,textarea", form).filter((i) => !i.disabled && i.willValidate && !check(i));
    if (bad.length) { bad[0].focus(); return; }
    status.className = "status"; status.textContent = "";
    const fd = new FormData(form), data = {};
    for (const k of new Set(fd.keys())) data[k] = fd.getAll(k).join("; ");
    data.page = location.pathname;
    if (widget !== null && window.turnstile) data["cf-turnstile-response"] = window.turnstile.getResponse(widget) || "";
    btn.disabled = true;
    try {
      if (document.body.dataset.preview) throw new Error("preview");
      const res = await fetch("/api/lead", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });
      if (!res.ok) throw new Error(String(res.status));
      const done = $("template", form.parentElement).content.firstElementChild.cloneNode(true);
      form.replaceWith(done); done.tabIndex = -1; done.focus(); done.scrollIntoView({ block: "center" });
    } catch (err) {
      status.className = "status bad";
      status.textContent = err.message === "preview"
        ? "This is a preview, so nothing was sent. The form works once the site is on Cloudflare."
        : `Your request didn't go through. Call Jan at ${PHONE}, or try again in a few minutes.`;
      if (widget !== null && window.turnstile) window.turnstile.reset(widget);
      btn.disabled = false;
    }
  });
});
