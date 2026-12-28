const $ = id => document.getElementById(id);
const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
let session = null, recognition = null, listening = false, busy = false, speechBuffer = '', silenceTimer = null;

function notice(message) { $('notice').textContent = message; }
function status(message) { $('status').textContent = message; }
function bubble(role, text) {
  const el = document.createElement('div');
  el.className = 'bubble ' + role;
  const label = document.createElement('b');
  label.textContent = {student:'You', margaret:'Margaret', trainer:'Trainer guidance'}[role];
  el.append(label, document.createTextNode(text));
  $('transcript').append(el);
  $('transcript').scrollTop = $('transcript').scrollHeight;
}
function speak(text) {
  if (!$('audio').checked || !('speechSynthesis' in window)) return;
  window.speechSynthesis.cancel();
  const speech = new SpeechSynthesisUtterance(text);
  speech.lang = 'en-AU'; speech.rate = 0.88;
  const voices = speechSynthesis.getVoices();
  const voice = voices.find(v => v.lang === 'en-AU') || voices.find(v => v.lang.startsWith('en'));
  if (voice) speech.voice = voice;
  window.speechSynthesis.speak(speech);
}
async function api(path, data) {
  const res = await fetch('/api/' + path, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)});
  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Request failed');
  return result;
}
function stopMic() {
  clearTimeout(silenceTimer);
  if (recognition && listening) { try { recognition.stop(); } catch (_) {} }
  listening = false;
  $('mic').textContent = '● Speak';
}
function setActive(active) {
  $('start').hidden = active;
  $('mic').hidden = !active || !Recognition;
  $('end').hidden = !active;
  $('pause').hidden = !active;
  $('form').hidden = !active;
}
function review(result) {
  session = null; stopMic(); setActive(false);
  status(result.state.status === 'trainer' ? 'Paused' : 'Complete');
  const box = $('feedback'); box.replaceChildren(); box.hidden = false;
  const title = document.createElement('h3'); title.textContent = 'Communication review'; box.append(title);
  const list = document.createElement('ul');
  for (const item of result.feedback || []) {
    const li = document.createElement('li'); li.textContent = item; list.append(li);
  }
  box.append(list);
}
$('start').onclick = async () => {
  if (busy) return;
  busy = true; $('start').disabled = true;
  try {
    const result = await api('session', {});
    session = result.session;
    $('transcript').replaceChildren(); $('feedback').hidden = true;
    setActive(true); status('In session');
    const greeting = "Hello dear. I'm Margaret. I don't think I want a shower today. It's chilly in there.";
    bubble('margaret', greeting); speak(greeting);
    notice(Recognition ? 'Tap Speak, allow microphone access, then talk. You can also type.' : 'Speech input is unavailable in this browser. Please use Chrome or type a response.');
  } catch (e) { notice(e.message); }
  finally { busy = false; $('start').disabled = false; }
};
async function send(text) {
  if (!session || busy || !text.trim()) return;
  stopMic();
  busy = true; $('mic').disabled = true; $('end').disabled = true;
  status('Responding');
  try {
    const result = await api('turn', {session, text});
    const history = result.state.history;
    bubble('student', text);
    const reply = history[history.length - 1];
    bubble(reply.role, reply.text); speak(reply.text);
    if (result.state.status !== 'active') review(result); else status('In session');
    $('input').value = '';
  } catch (e) { notice(e.message); status('In session'); }
  finally { busy = false; $('mic').disabled = false; $('end').disabled = false; }
}
$('form').onsubmit = e => { e.preventDefault(); send($('input').value); };
$('end').onclick = async () => {
  if (!session || busy) return;
  busy = true; stopMic();
  if ('speechSynthesis' in window) speechSynthesis.cancel();
  try { review(await api('end', {session})); }
  catch (e) { notice(e.message); }
  finally { busy = false; }
};
$('pause').onclick = async () => {
  if (!session || busy) return;
  busy = true; stopMic();
  if ('speechSynthesis' in window) speechSynthesis.cancel();
  try {
    const result = await api('pause', {session});
    const guidance = 'The simulation is paused. Please contact your trainer before continuing.';
    bubble('trainer', guidance); speak(guidance); review(result);
  } catch (e) { notice(e.message); }
  finally { busy = false; }
};
$('audio').onchange = () => { if (!$('audio').checked && 'speechSynthesis' in window) speechSynthesis.cancel(); };
function finishListening() {
  clearTimeout(silenceTimer);
  const text = speechBuffer.trim();
  speechBuffer = '';
  if (recognition && listening) { listening = false; try { recognition.stop(); } catch (_) {} }
  if (text) send(text);
}
$('mic').onclick = () => {
  if (listening) { finishListening(); return; }
  if (!Recognition || busy) return;
  if ('speechSynthesis' in window) speechSynthesis.cancel();
  recognition = new Recognition();
  speechBuffer = '';
  recognition.lang = 'en-IN'; recognition.interimResults = true; recognition.continuous = true;
  recognition.onresult = e => {
    for (let i = e.resultIndex; i < e.results.length; i++) {
      if (e.results[i].isFinal) speechBuffer += (speechBuffer ? ' ' : '') + e.results[i][0].transcript.trim();
    }
    clearTimeout(silenceTimer);
    if (speechBuffer) silenceTimer = setTimeout(() => finishListening(), 1400);
    notice(speechBuffer ? 'Heard: “' + speechBuffer + '” — keep speaking or tap Stop.' : 'Listening. Speak your response now.');
  };
  recognition.onerror = e => { clearTimeout(silenceTimer); listening = false; $('mic').textContent = '● Speak'; notice('Microphone: ' + e.error + '. Check browser permissions or type a response.'); };
  recognition.onend = () => {
    if (listening && speechBuffer.trim()) finishListening();
    else { listening = false; $('mic').textContent = '● Speak'; if (!busy && session) status('In session'); }
  };
  try {
    recognition.start(); listening = true; $('mic').textContent = '■ Stop & send'; status('Listening');
    notice('Speak naturally. Tap Stop & send when finished.');
  } catch (e) { notice(e.message); stopMic(); }
};
