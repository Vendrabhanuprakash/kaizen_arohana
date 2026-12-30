(function () {
  "use strict";
  const origin = "https://onecompiler.com";
  const languages = {python:"main.py",java:"Main.java",c:"main.c",cpp:"main.cpp"};
  window.kaCreateCompiler = function(mount, language, code) {
    if (!Object.hasOwn(languages, language)) return;
    const url = new URL(origin + "/embed/" + language);
    for (const [k,v] of Object.entries({listenToEvents:"true",hideLanguageSelection:"true",hideNew:"true",hideNewFileOption:"true",hideTitle:"true"})) url.searchParams.set(k,v);
    const iframe = document.createElement("iframe");
    iframe.title = "Online " + language + " compiler";
    iframe.src = url.href; iframe.referrerPolicy = "no-referrer";
    iframe.setAttribute("sandbox","allow-scripts allow-same-origin allow-forms allow-downloads");
    iframe.className = "ka-compiler-frame";
    iframe.addEventListener("load", function () {
      if (typeof code === "string" && code.length <= 50000) iframe.contentWindow.postMessage({eventType:"populateCode",language,files:[{name:languages[language],content:code}]},origin);
    }, {once:true});
    mount.replaceChildren(iframe);
  };
  const open = document.getElementById("compiler-open");
  if (open) open.addEventListener("click", function(){
    window.kaCreateCompiler(document.getElementById("compiler-mount"),document.getElementById("compiler-language").value);
    open.textContent = "Reload selected language";
  });
})();
