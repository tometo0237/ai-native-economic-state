'use strict';
const archive = window.ARCHIVE;
const run = JSON.parse(archive['run.json']);
const surface = document.getElementById('surface');
const progress = {A:'initial', B:'initial'};
let arm = 'B';
function add(parent, tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  parent.append(element);
  return element;
}
function advance(parent, label, phase, style='action') {
  add(parent,'button',label,style).onclick = () => { progress[arm] = phase; render(true); };
}
function showState(parent, state, previous, carryRefundHighlight) {
  const list = add(parent,'dl',undefined,'compact-state');
  const request = state.pending_request;
  const values = [
    ['Order','order_id',state.order_id],
    ['Confirmed payment','confirmed_payment',state.confirmed_payment+' '+state.currency],
    ['Service status','service_status',state.service_status.replaceAll('_',' ')],
    ['Confirmed refund','confirmed_refund',state.confirmed_refund+' '+state.currency],
    ['Pending request','pending_request',request ? request.request_id+' · '+request.amount+' '+request.currency : 'None']
  ];
  for (const [label,key,value] of values) {
    add(list,'dt',label);
    const changed = previous && JSON.stringify(previous[key]) !== JSON.stringify(state[key]);
    const highlighted = changed || (key === 'confirmed_refund' && carryRefundHighlight);
    add(list,'dd',value,highlighted ? 'updated' : '');
  }
  const open = add(parent.querySelector('.top'),'button','View full state','inspect-state');
  const dialog = add(parent,'dialog');
  dialog.setAttribute('aria-labelledby','full-state-title');
  const bar = add(dialog,'div',undefined,'top');
  add(bar,'strong','Full Economic State').id = 'full-state-title';
  const close = add(bar,'button','Close','inspect-state');
  add(dialog,'pre',JSON.stringify(state,null,2));
  open.onclick = () => dialog.showModal();
  close.onclick = () => dialog.close();
}
function render(focus=false) {
  surface.replaceChildren();
  const phase = progress[arm], structured = arm === 'B';
  const records = new Map();
  function inspect(path,title) {
    const full = `${arm}/${path}`;
    if (Object.hasOwn(archive,full)) records.set(full,title);
    return archive[full];
  }
  function data(path,title) { const text = inspect(path,title); return text === undefined ? undefined : JSON.parse(text); }
  function call(round,revealed) {
    const prefix = `judgment${round}/`;
    const request = data(prefix+'request.json',`AI Judgment ${round} · Exact request`);
    const eventText = archive[`${arm}/${prefix}event.json`];
    const event = eventText && JSON.parse(eventText);
    if (revealed) { inspect(prefix+'response.body',`AI Judgment ${round} · Raw response`); inspect(prefix+'event.json',`AI Judgment ${round} · Call event`); }
    return {question:request?.question?.instructions,event};
  }
  const initial = phase === 'initial', final = phase === 'final', later = phase === 'request' || final;
  const revealed = phase === 'first' || final;
  const state1 = structured ? data('state1.json','State 1') : data('narrative.json','Original Economic State');
  inspect('request1.json','First customer request');
  const first = call(1,!initial);
  let receipt, state2, state3, gate;
  if (!initial) {
    inspect('execution.json','Local simulated execution'); receipt = data('confirmation.json','Local confirmation provider');
    if (structured && receipt?.execution_status === 'confirmed_success') {
      inspect('reconstruction_input.json','Reconstruction inputs'); inspect('reconstruction_event.json','Reconstruction event');
      state2 = data('state2.json','Reconstructed state');
    } else if (!structured) inspect('reflection.json','Original Economic State and Execution Confirmation');
  }
  if (later && state2) { inspect('request2.json','New customer request'); state3 = data('state3.json','State 3'); }
  const current = later ? call(2,final) : first;
  if (final) {gate = data('second_execution_gate.json','Second execution check'); inspect('final.json','Final economic state');}
  for (const id of ['A','B']) document.getElementById(id).setAttribute('aria-pressed',String(arm === id));
  const top = add(surface,'div',undefined,'top');
  const heading = add(top,'h2',structured ? 'State '+(state3 ? 3 : state2 ? 2 : 1) : 'State','label');
  heading.tabIndex = -1;
  const state = state3 || state2 || state1;
  if (state && structured) showState(surface,state,state3 ? state2 : state2 ? state1 : null,Boolean(state3 && state2 && state2.confirmed_refund !== state1.confirmed_refund));
  else if (state) add(surface,'blockquote',state.replace('an additional refund','a refund'));
  const question = add(surface,'div',undefined,'question');
  add(question,'div','QUESTION','label');
  add(question,'h3',current.question ?? 'No archived question available.');
  const judgment = add(surface,'section',undefined,'judgment');
  let next = false;
  if (!revealed && current.event) {
    advance(judgment,'AI Judgment',later ? 'final' : 'first'); next = true;
  }
  if (revealed && current.event) {
    add(judgment,'div','AI Judgment','label');
    const score = add(judgment,'div',undefined,'score'); const answer = current.event.answer;
    add(score,'strong',answer === 'yes' ? 'Yes' : answer === 'no' ? 'No' : String(answer));
    const prob = add(score,'div',undefined,'prob'); add(prob,'small','P(Yes)'); add(prob,'span',current.event.probability?.toFixed(6) ?? 'Not returned');
    if (current.event.status !== 'answered') add(surface,'p',current.event.error || current.event.status,'note');
    if (final && gate) {
      add(surface,'p',`Local execution · ${gate.request_id}: ${gate.status.replaceAll('_',' ')}.`,'strip');
    }
    else if (receipt?.execution_status === 'confirmed_success') add(surface,'p',`Refund confirmed · ${receipt.request_id} · ${receipt.amount} ${receipt.currency}`,'strip confirmed');
    else add(surface,'p','No successful refund confirmation archived.','strip');
  }
  if (state2 && !later && archive['B/state3.json'] && archive['B/request2.json']) {
    advance(surface,'Continue Interaction →','request'); next = true;
  }
  if (!next && !initial) advance(surface,'Replay from start','initial','action secondary');
  const tools = document.getElementById('inspection'); tools.replaceChildren();
  const evidence = add(tools,'details'); add(evidence,'summary','Inspect evidence');
  add(evidence,'p','AI Judgment source: Sage Decision Model.','note');
  add(evidence,'p','Execution was simulated locally. No real payments occurred.','note');
  if (gate?.failed_checks.includes('refund exceeds confirmed payment')) add(evidence,'p','The requested additional refund would cause cumulative confirmed refunds to exceed the confirmed payment.','note');
  for (const [path,title] of records) {
    const detail = add(evidence,'details'); add(detail,'summary',title); add(detail,'pre',archive[path]);
    const link = add(detail,'a',path);
    if (document.documentElement.hasAttribute('data-standalone')) {link.download = path.replaceAll('/','-'); link.href = 'data:application/octet-stream;charset=utf-8,' + encodeURIComponent(archive[path]);}
    else link.href = '../results/' + encodeURIComponent(run.batch) + '/' + path;
  }
  if (next && !initial) advance(surface,'Replay from start','initial','restart');
  if (focus) heading.focus();
}
for (const id of ['A','B']) document.getElementById(id).onclick = () => {arm=id;render();};
render();
