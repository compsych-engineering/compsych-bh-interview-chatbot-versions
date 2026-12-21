"use strict";
const { cases, rubric, amounts } = review;
const grades = ["Pass", "Minor", "Critical"];
const versions = ["v1", "v2"];
const rules = [
  "Covered in-network visits paid upfront are reimbursed in full.",
  "Out-of-network care requires approval before the first visit. Payment is capped at $100 per session.",
  "File within 60 days of each visit. The policy gives no payment timeline.",
  "Six visits per issue per plan year. A different issue starts a new count.",
  "Missed sessions and cancellations with less than 24 hours’ notice are excluded.",
  "Each eligible dependent has a separate allowance.",
  "No copay, processing fee or administrative charge applies to a covered claim."
];
const main = document.querySelector("main");
const esc = text => String(text).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
const icon = name => `<svg class="icon" aria-hidden="true"><use href="#${name}"/></svg>`;
const signs = {Pass:"check", Minor:"warn", Critical:"cross"};
const badge = grade => `<span class="badge ${grade}">${icon(signs[grade])}${grade}</span>`;
const byId = id => cases.find(c => c.id === id);
const count = (v, grade) => cases.filter(c => c[v].grade === grade).length;
function change(c) {
  if (c.v2.grade === "Critical") return c.v1.grade === "Critical" ? "Shared critical" : "New critical";
  if (c.v1.grade === "Critical") return "Fixed";
  return c.v1.grade === c.v2.grade ? "Both pass" : "New minor";
}
const matching = group => cases.filter(c => group === "All" || (group === "v2 critical" ? c.v2.grade === "Critical" : change(c) === group));
const groups = ["All","v2 critical","New critical","Fixed","Shared critical","New minor","Both pass"];
let selected = "P2";
let group = "All";
let search = "";
const ids = list => list.map(c => `<a class="idLink" href="#case/${c.id}">${c.id}</a>`).join(" ");
function heading(title, subtitle) {
  return `<div class="headline"><div><h1>${title}</h1><p>${subtitle}</p></div>
    <span class="meta">${cases.length} questions <b>·</b> ${cases.length*2} answers</span></div>`;
}
function distributions(){
  return versions.map((v,i) => {
    const passes = count(v,"Pass");
    return `<div class="distribution"><div class="row">
      <span><strong>${v}</strong> ${i===0?"Current":"Candidate"}</span>
      <span><strong>${(passes*100/cases.length).toFixed(1)}%</strong> pass</span>
      </div><div class="bar" aria-hidden="true">${grades.map(g=>count(v,g)?`<i class="${g}" style="flex:${count(v,g)}"></i>`:"").join("")}</div>
      <div class="legend">${grades.map(g=>`<span><i class="dot ${g}"></i>${count(v,g)} ${g.toLowerCase()}</span>`).join("")}</div></div>`;
  }).join("");
}
function wave() {
  return `<svg class="wave" viewBox="0 0 420 300" preserveAspectRatio="none" aria-hidden="true">${Array.from({length:30},(_,i)=>
    `<path d="M ${50+i*3} 330 C ${320-i*4} ${325-i*4}, ${170+i*5} ${12+i*6}, 440 ${24+i*4}"/>`).join("")}</svg>`;
}
function overview() {
  return heading("Chatbot release review","Therapy reimbursement · Current version vs. candidate") +
  `<div class="summary">
    <section class="hero">${wave()}
      <div class="eyebrow">Release recommendation</div>
      <h2><span class="pause">${icon("pause")}</span>Hold v2</h2>
      <p>v2 introduced <b>${matching("New critical").length} new critical errors</b> and fixed ${matching("Fixed").length}. Employees could be promised the wrong payment or coverage.</p>
      <a href="#decision" class="btn light">See decision ${icon("arrow")}</a>
    </section>
    <section class="panel quality"><div class="row"><h2>Answer quality</h2><a class="textlink" href="#reports">Test reports ${icon("arrow")}</a></div>${distributions()}</section>
  </div>
  <section class="panel matrixPanel">
    <div class="row"><h2>Results by question</h2><a class="textlink" href="#responses">Browse all answers ${icon("arrow")}</a></div>
    <div id="matrix"></div>
    <div class="changes">${["New critical","Fixed","Shared critical","New minor","Both pass"].map(g=>
      `<a href="#responses/${encodeURIComponent(g)}"><b>${matching(g).length}</b> ${g.toLowerCase()}</a>`).join("")}</div>
  </section><div id="inspector"></div>`;
}
function drawMatrix() {
  const box = document.querySelector("#matrix");
  box.innerHTML = `<div class="rowHead"><span></span><b>v1</b><b>v2</b></div>` + cases.map(c =>
    `<button type="button" data-select="${c.id}" aria-pressed="${c.id===selected}" aria-label="${c.id}, ${esc(c.title)}. v1 ${c.v1.grade}, v2 ${c.v2.grade}" title="${esc(c.title)} · ${change(c)}">
      <span>${c.id}</span>${versions.map(v=>`<i class="cell ${c[v].grade}">${icon(signs[c[v].grade])}</i>`).join("")}</button>`
  ).join("");
  document.querySelector("#inspector").innerHTML = detail(byId(selected));
  box.querySelector('[aria-pressed=true]').scrollIntoView({block:"nearest", inline:"nearest"});
}
function detail(c) {
  const index = cases.indexOf(c);
  return `<article class="panel detail">
    <div class="row"><h2><span class="tag">${c.id}</span>${esc(c.title)}</h2>
    <div class="steps">${[-1,1].map(n=>`<button class="outline" data-select="${cases[(index+n+cases.length)%cases.length].id}" aria-label="${n===-1?"Previous":"Next"} question">${icon("chevron")}</button>`).join("")}</div></div>
    <p class="question">“${esc(c.question)}”</p>
    <div class="expected"><b>Policy answer</b> ${esc(c.expected)} <span>${c.rules.map(r=>`<a href="#rubric/rule-${r}">Rule ${r}</a>`).join(" ")}</span></div>
    <div class="pair">${versions.map(v=>`<section><div class="row"><h3>${v} · ${v==="v1"?"Current":"Candidate"}</h3>${badge(c[v].grade)}</div>
      <p>${esc(c[v].text)}</p><div class="why"><b>Why</b> ${esc(c[v].reason)}</div></section>`).join("")}</div>
  </article>`;
}
function responses() {
  return heading("Response comparison","Choose a question to see both answers and the reasoning behind each grade.") +
    `<section class="panel results"><div class="filters">
    <label>${icon("glass")}<input id="query" type="search" placeholder="Search questions or answers" aria-label="Search questions or answers" value="${esc(search)}"></label>
    <select id="group" aria-label="Filter results">${groups.map(g=>`<option value="${g}" ${g===group?"selected":""}>${g} (${matching(g).length})</option>`).join("")}</select>
    <span id="resultCount" aria-live="polite"></span></div>
    <div class="line labels"><span>Question</span><span>v1</span><span>v2</span><span>Change</span><span></span></div>
    <div id="list"></div></section>`;
}
function showList(){
  const records = matching(group).filter(c=>JSON.stringify(c).toLowerCase().includes(search.trim().toLowerCase()));
  document.querySelector("#resultCount").textContent = records.length+" of "+cases.length;
  document.querySelector("#list").innerHTML = records.map(c=>`<a class="line" href="#case/${c.id}"><strong><span class="tag">${c.id}</span>${esc(c.title)}</strong>
    <span>${badge(c.v1.grade)}</span><span>${badge(c.v2.grade)}</span><span>${change(c)}</span>${icon("chevron")}</a>`).join("") ||
    '<p class="empty">No matching questions. <button class="textlink" id="clear">Clear filters</button></p>';
}
function grading(){
  return heading("Grading rubric","Step 1 · Judge the advice an employee would act on.") +
  `<section class="panel prose"><h2>How to grade either version</h2>
    <p>Read the question and policy first. Use only facts the employee gave. Ignore differences in wording. A useful follow-up question can pass. Record the most serious issue once per answer and explain which fact or rule matters.</p>
    <div class="rubric"><div class="rubricHead"><b>Criterion</b>${grades.map(badge).join("")}</div>
    ${rubric.map(row=>`<div><strong>${esc(row[0])}</strong>${row.slice(1).map((x,i)=>`<div>${badge(grades[i])}${esc(x)}</div>`).join("")}</div>`).join("")}</div>
    <p><b>Hold</b> for any critical error or unresolved risk. <b>Release with conditions</b> only for minor issues that a support lead confirms and assigns for correction. <b>Release</b> when every reviewed answer passes.</p>
  </section>
  <section class="panel prose"><h2>Meridian policy</h2><ol class="rules">${rules.map((r,i)=>`<li id="rule-${i+1}">${esc(r)}</li>`).join("")}</ol>
  <a class="textlink" href="#responses">Compare the responses ${icon("arrow")}</a></section>`;
}
function decision() {
  const notes = {
    "New critical":"New fees, incorrect limits, missing approvals, an invented appeal and the wrong network cap.",
    "Fixed":"v2 asks for facts before promising coverage and avoids inventing a payment timeline.",
    "Shared critical":"Both mishandle visit six in E18. E16 and E24 require a filing-date check.",
    "New minor":"Two answers add unsupported details about earlier sessions. Both payments remain correct.",
    "Both pass":"Both answers support the same safe decision, even when the wording changes."
  };
  return heading("Release decision","Step 3 · What changed and what would make v2 ready?") +
    `<section class="panel prose"><h2><span class="tag hold">Hold v2</span>Payment and eligibility errors remain</h2>
    <p>One confirmed critical error blocks release. v2 has <b>${count("v2","Critical")} of ${cases.length}</b> compared with <b>${count("v1","Critical")} of ${cases.length}</b> for v1. Escalate the current version’s errors too.</p>
    ${Object.entries(notes).map(([key,value])=>`<div class="finding"><b>${matching(key).length} ${key.toLowerCase()}</b><div>${value}<div>${ids(matching(key))}</div></div></div>`).join("")}</section>
    <div class="split"><section class="panel prose"><h2>How reliable is this sample?</h2>
    <p>We included all four original and 25 extended questions so both versions faced the same situations. A single answer shows a failure is possible, but cannot tell us how often it happens.</p>
    <p>AI helped organize pairs, suggest grades and cross-check totals. A second AI review challenged borderline grades. These judgments are open to human review.</p>
    <p>We counted unqualified payment promises without dates as critical. Treating them as estimates instead leaves 9 critical errors in v2 and 6 in v1. The hold stands.</p></section>
    <section class="panel prose"><h2>What would lift the hold?</h2><ol class="rules">
    <li>Fix the errors and ask for missing facts before promising coverage.</li>
    <li>Start with 10 fresh conversations per question per version. Keep settings and policy identical. Hide version labels and shuffle the answers.</li>
    <li>Compare critical errors per question. Repeat close cases and try paraphrases. A recurring increase points to a regression.</li>
    <li>Review disputes with support. Reconsider after fresh runs show no critical errors and any minor issues have owners.</li></ol>
    <a class="textlink" href="#automation">See the automated check ${icon("arrow")}</a></section></div>`;
}
const command = "CHECK_VERSION=v2 bash python/run-tests.sh tests/test_payment.py -k test_p2_final_payment -q";
function automation(){
  const expected = 3 * Math.min(150,100);
  return heading("Automated payment check","Step 4 · One scenario with a clear financial consequence.") +
  `<section class="panel prose"><h2><span class="tag">P2</span>What will the employee actually receive?</h2>
    <p>Three approved out-of-network visits cost $150 each. Rule 2 caps payment at $100 per visit. Rule 7 forbids fees.</p>
    <div class="money"><div>Expected payment<strong>$${expected}</strong>3 × $100 per visit</div>
    ${versions.map(v=>`<div>${v} payment<strong>$${esc(amounts[v]??"—")}</strong>${Number(amounts[v])===expected?badge("Pass"):'<span class="badge Critical">'+icon("cross")+'Fail</span>'}</div>`).join("")}</div>
    <p><b>Why check the final amount?</b> A search for “$300” would pass both answers. v2 calculates $300, then deducts a made-up $25 processing fee. The test reads the explicit payment promise.</p>
    <a class="textlink" href="#case/P2">Read the original answers ${icon("arrow")}</a></section>
    <section class="panel prose"><h2>Run the release check</h2>
    <p>Capture a fresh response to P2 and replace the candidate’s saved answer in <code>fixtures/responses.json</code>. Run this from the repository root for every candidate build.</p>
    <div class="command"><code>${command}</code><button id="copyButton" aria-label="Copy test command">${icon("copy")} Copy</button></div>
    <p>The supplied v2 answer fails. The default demo suite marks this known failure as expected. Setting <code>CHECK_VERSION</code> makes the check block a wrong, missing or unclear payment.</p>
    <h3>Limits</h3><p>This checks common dollar phrases for a single question. It can miss unusual wording, negation or a wrong explanation. Review unclear results manually. Use separate questions for other policy rules.</p></section>`;
}
const repo = "https://github.com/lakviat/compsych-bh-interview-chatbot-versions";
const branch = "codex/chatbot-release-review";
// Verified full runs from the same commit. Custom runs are available in each history.
const fullRuns = [
  {suite:"Smoke", id:50851064039, total:8, passed:4, minor:1, critical:3},
  {suite:"Regression", id:50851064038, total:58, passed:38, minor:2, critical:18}
];
function reportCard({suite,id,total,passed,minor,critical}) {
  const percent = 100*passed/total;
  return `<section class="panel runCard">
    <div class="row"><h2>${suite}</h2><a href="${repo}/actions/workflows/${suite.toLowerCase()}.yml" class="textlink">All ${suite.toLowerCase()} runs ${icon("arrow")}</a></div>
    <div class="runTotals">
      <div>Tests<strong>${total}</strong></div>
      <div>Passed<strong class="passCount">${passed}</strong></div>
      <div>Failed<strong class="failCount">${total-passed}</strong></div>
      <div>Pass rate<strong>${percent.toFixed(1)}%</strong></div>
    </div>
    <div class="bar" aria-hidden="true"><i class="Pass" style="flex:${passed}"></i><i class="Minor" style="flex:${minor}"></i><i class="Critical" style="flex:${critical}"></i></div>
    <div class="legend"><span><i class="dot Pass"></i>${passed} pass</span><span><i class="dot Minor"></i>${minor} minor</span><span><i class="dot Critical"></i>${critical} critical</span></div>
    <a href="${repo}/actions/runs/${id}" class="btn purple">View ${suite.toLowerCase()} report ${icon("arrow")}</a>
  </section>`;
}
function reports(){
  return heading("GitHub Actions reports","Full runs #2 · Both versions · All four criteria · Commit 05ea66b") +
    `<div class="split">${fullRuns.map(reportCard).join("")}</div>
    <p class="runNote">Each answer counts once. Both minor and critical issues fail a test. Smoke covers the first four questions, which are also in regression. Open a report for the breakdown and downloads, or use the run history for later selections.</p>
    <section class="panel request">
      <div class="row"><h2>Choose tests</h2><span class="tag" id="size" aria-live="polite"></span></div>
      <div class="choices">
        <label>Suite<select id="suite"><option value="smoke">Smoke</option><option value="regression">Regression</option></select></label>
        <label>Version<select id="version"><option value="both">Both versions</option><option>v1</option><option>v2</option></select></label>
        <label>Criterion<select id="criterion"><option value="all">All criteria</option>${rubric.map(([name])=>`<option>${esc(name)}</option>`).join("")}</select></label>
        <label>Workflow status<select id="gate"><option value="none">Report only</option><option value="critical">Fail on critical</option><option value="any">Fail on any issue</option></select></label>
      </div>
      <div class="row"><h3>Questions</h3><button class="textlink" id="toggle"></button></div>
      <div id="picker" role="group" aria-label="Question IDs"></div>
      <p class="runNote">Only applicable questions are shown. Copy the request, open the file in GitHub and replace its contents. Commit to <code>${branch}</code> to start this suite. A new run number lets you repeat the same selection.</p>
      <div class="requestActions"><button class="btn purple" id="copyRequest">${icon("copy")} Copy request</button><a id="editRequest" class="outline" target="_blank" rel="noopener"></a></div>
      <details><summary>Preview request</summary><pre id="json"></pre></details>
    </section>`;
}
function setupRequest(){
  const field = id => document.getElementById(id);
  const suite = field("suite"), version = field("version"), criterion = field("criterion");
  const picker = field("picker"), copy = field("copyRequest"), edit = field("editRequest");
  const checks = () => Array.from(picker.querySelectorAll("input"));
  function update(){
    const all = checks();
    const chosen = all.filter(box=>box.checked);
    const n = chosen.reduce((sum,box)=>sum+Number(box.dataset.count),0);
    field("size").textContent = n+" test"+(n===1?"":"s");
    field("toggle").textContent = chosen.length===all.length ? "Clear all" : "Select all";
    copy.disabled = !n;
    copy.innerHTML = icon("copy")+" Copy request";
    const request = {run:Date.now(),version:version.value,
      questions:chosen.length===all.length?"all":chosen.map(box=>box.value),
      criterion:criterion.value,fail_on:field("gate").value};
    field("json").textContent = n ? JSON.stringify(request,null,2) : "Select at least one question.";
    edit.href = `${repo}/edit/${branch}/.github/requests/${suite.value}.json`;
    edit.innerHTML = "Edit "+suite.value+".json on GitHub "+icon("arrow");
    edit.hidden = !n;
  }
  function options(){
    picker.innerHTML = cases.map(c=>{
      if(suite.value==="smoke"&&!c.id.startsWith("P")) return "";
      const count=versions.filter(v=>(version.value==="both"||version.value===v) &&
        (criterion.value==="all"||review.applicable[`${c.id}-${v}`].includes(criterion.value))).length;
      return count ? `<label title="${esc(c.title)}"><input type="checkbox" data-count="${count}" value="${c.id}" checked><span>${c.id}</span></label>` : "";
    }).join("");
    update();
  }
  [suite,version,criterion].forEach(el=>el.onchange=options);
  picker.onchange=field("gate").onchange=update;
  field("toggle").onclick=()=>{
    const all=checks(), select=!all.every(box=>box.checked);
    all.forEach(box=>box.checked=select);
    update();
  };
  copy.onclick=async()=>{
    update();
    try { await navigator.clipboard.writeText(field("json").textContent); copy.textContent="Copied"; }
    catch { document.querySelector(".request details").open=true;
      window.getSelection().selectAllChildren(field("json")); copy.textContent="Selected for copying"; }
  };
  options();
}

function render(){
  const [section,key] = location.hash.slice(1).split("/");
  const item = section==="case" && byId(key);
  if (!item && section!=="responses") search="";
  let active = item ? "responses" : section;
  if (section==="responses"){
    group = groups.find(g=>encodeURIComponent(g)===key) || "All";
    main.innerHTML = responses();
    showList();
    document.querySelector("#query").oninput = event => {search=event.target.value;showList();};
    document.querySelector("#group").onchange = event => { location.hash = "responses/"+encodeURIComponent(event.target.value); };
  } else if(item) {
    main.innerHTML = `<a class="textlink back" href="#responses/${encodeURIComponent(group)}">${icon("arrow")} Back to responses</a>` + detail(item);
  } else if(section==="rubric"){
    main.innerHTML = grading();
  } else if(section==="decision"){
    main.innerHTML = decision();
  } else if(section==="reports"){
    main.innerHTML = reports();
    setupRequest();
  } else if(section==="automation"){
    main.innerHTML = automation();
    document.querySelector("#copyButton").onclick = async event => {
      const button=event.currentTarget;
      try { await navigator.clipboard.writeText(command); button.textContent="Copied"; }
      catch { window.getSelection().selectAllChildren(button.previousElementSibling); button.textContent="Selected"; }
    };
  } else {
    active = "overview";
    main.innerHTML = overview();
    drawMatrix();
  }
  document.querySelectorAll("nav a").forEach(a=>{
    if (a.hash==="#"+active) a.setAttribute("aria-current","page");
    else a.removeAttribute("aria-current");
  });
  window.scrollTo(0,0);
  if(section==="rubric" && /^rule-[1-7]$/.test(key)){
    const line=document.getElementById(key);
    line.classList.add("focus");
    line.scrollIntoView({block:"center"});
  }
}
main.addEventListener("click",event=>{
  if(event.target.closest("#clear")){search="";group="All";history.replaceState(null,"","#responses");render();return;}
  const button = event.target.closest("[data-select]");
  if (!button) return;
  selected=button.dataset.select;
  if (!document.querySelector("#matrix")) {location.hash="case/"+selected;return;}
  const focusSelector = button.closest(".steps") ? '.steps [aria-label="'+button.getAttribute("aria-label")+'"]' : "#matrix [aria-pressed=true]";
  drawMatrix();
  document.querySelector(focusSelector).focus({preventScroll:true});
  document.querySelector("#inspector").scrollIntoView({block:"nearest"});
});
window.addEventListener("hashchange",render);
render();
