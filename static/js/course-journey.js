(() => {
  "use strict";
  document.querySelectorAll(".progress-oasis-bar[data-progress]").forEach(bar => {
    bar.style.width = `${Number(bar.dataset.progress) || 0}%`;
  });
  const form = document.getElementById("journey-practice-form");
  if (form) {
    const result = document.getElementById("practice-feedback");
    const submit = document.getElementById("practice-check");
    const passed = document.getElementById("practice-passed");
    const progress = document.getElementById("practice-progress");
    const selects = [...form.querySelectorAll("select[name='order_answer']")];
    function refreshOptions() {
      const picked = selects.map(s => s.value).filter(v => v !== "");
      selects.forEach(s => [...s.options].forEach(o => {
        o.disabled = !!o.value && o.value !== s.value && picked.includes(o.value);
      }));
    }
    selects.forEach(s => s.addEventListener("change", refreshOptions));
    form.addEventListener("submit", async event => {
      event.preventDefault();
      submit.disabled = true;
      submit.textContent = "Checking…";
      try {
        const response = await fetch(location.pathname, {
          method: "POST", body: new FormData(form),
          credentials: "same-origin", headers: {"Accept": "application/json"}
        });
        if (!response.ok) throw new Error("Unavailable");
        const data = await response.json();
        result.className = "journey-feedback " + (data.correct ? "is-correct" : "is-incorrect");
        result.textContent = data.message;
        result.focus({preventScroll:true});
        if (data.passed && passed.classList.contains("d-none")) {
          passed.classList.remove("d-none");
          if (progress) {
            const match = progress.textContent.match(/(\d+) of (\d+)/);
            if (match) progress.textContent = `${Math.min(Number(match[1])+1, Number(match[2]))} of ${match[2]} practice activities passed`;
          }
        }
      } catch (error) {
        result.className = "journey-feedback is-incorrect";
        result.textContent = "Could not check the answer. Please try again or refresh if your session expired.";
      } finally {
        submit.disabled = false;
        submit.textContent = "Check answer";
      }
    });
  }

  const lab = document.getElementById("journey-lab");
  if (lab) {
    const editor = document.getElementById("lab-code");
    const note = document.getElementById("lab-status");
    const run = document.getElementById("lab-run");
    const output = document.getElementById("lab-output");
    const copy = document.getElementById("lab-copy");
    const csrf = document.querySelector("[name=csrfmiddlewaretoken]")?.value;
    const key = lab.dataset.draftKey;
    try {
      const saved = localStorage.getItem(key);
      if (saved !== null) editor.value = saved;
    } catch { note.textContent = "Draft saving unavailable on this device."; }
    editor.addEventListener("input", () => {
      try {localStorage.setItem(key, editor.value); note.textContent = "Draft saved on this device.";}
      catch {note.textContent = "Draft saving unavailable on this device.";}
    });
    copy.addEventListener("click", async () => {
      try {await navigator.clipboard.writeText(editor.value); note.textContent = "Copied.";}
      catch {editor.select(); note.textContent = "Use your device’s copy command.";}
    });
    if (run) run.addEventListener("click", async () => {
      run.disabled = true; output.textContent = "Running…";
      try {
        const response = await fetch(lab.dataset.runUrl, {
          method: "POST", credentials: "same-origin",
          headers: {"Content-Type":"application/json", "X-CSRFToken":csrf || ""},
          body: JSON.stringify({language:lab.dataset.language, code:editor.value, stdin:document.getElementById("lab-stdin")?.value || ""})
        });
        const result = await response.json();
        output.textContent = [result.output, result.error].filter(Boolean).join("\n") || (result.status === "ok" ? "(No output)" : "Execution unavailable.");
      } catch {output.textContent = "Could not connect. Try again later.";}
      finally {run.disabled = false;}
    });
  }

  function button(text, cls) {
    const el = document.createElement("button");
    el.type = "button";
    el.className = cls;
    el.textContent = text;
    return el;
  }
  function previewDocument(code) {
    return `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; form-action 'none'; base-uri 'none'">` + code;
  }
  document.querySelectorAll(".doc-content .codehilite").forEach(block => {
    const pre = block.querySelector("pre");
    if (!pre) return;
    const code = pre.innerText;
    const actions = document.createElement("div");
    actions.className = "code-actions";
    const copy = button("Copy", "copy-code-btn");
    copy.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(code); copy.textContent = "Copied"; }
      catch { copy.textContent = "Select and copy"; }
      setTimeout(() => {copy.textContent = "Copy";}, 1800);
    });
    // Only offer a live preview when the code is HTML, not a non-working Python runner.
    if (/^\s*(?:<!doctype html|<(?:html|head|body|div|section|article|header|footer|form|table|ul|ol|p|h[1-6]|a|img|button|input|label|main)\b)/i.test(code)) {
      const open = button("Live preview", "try-code-btn");
      let panel;
      open.addEventListener("click", () => {
        if (panel) {
          panel.hidden = !panel.hidden;
          open.setAttribute("aria-expanded", String(!panel.hidden));
          return;
        }
        panel = document.createElement("section");
        panel.className = "journey-preview";
        const header = document.createElement("div");
        header.className = "journey-preview-header";
        const title = document.createElement("strong");
        title.textContent = "HTML sandbox";
        const render = button("Render", "btn btn-malachite btn-sm");
        const reset = button("Reset", "btn btn-outline-oasis btn-sm");
        header.append(title, reset, render);
        const layout = document.createElement("div");
        layout.className = "journey-preview-grid";
        const edit = document.createElement("textarea");
        edit.className = "journey-editor";
        edit.setAttribute("aria-label","Editable HTML");
        edit.spellcheck = false;
        edit.value = code;
        const frame = document.createElement("iframe");
        frame.title = "HTML preview";
        frame.setAttribute("sandbox", "allow-scripts");
        frame.srcdoc = previewDocument(code);
        render.addEventListener("click", () => { frame.srcdoc = previewDocument(edit.value); });
        reset.addEventListener("click", () => {edit.value = code; frame.srcdoc = previewDocument(code);});
        layout.append(edit, frame);
        panel.append(header, layout);
        block.insertAdjacentElement("afterend", panel);
        open.setAttribute("aria-expanded","true");
      });
      open.setAttribute("aria-expanded","false");
      actions.append(open);
    }
    actions.append(copy);
    block.append(actions);
  });
})();
