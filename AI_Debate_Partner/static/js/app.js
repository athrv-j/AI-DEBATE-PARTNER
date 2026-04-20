// ── State ──
const state = { topic:null, userSide:null, persona:null, firstTurn:null, sessionId:null, round:1, voiceEnabled:true, isThinking:false };

// ── DOM ──
const screens = { setup:document.getElementById('screen-setup'), debate:document.getElementById('screen-debate'), score:document.getElementById('screen-score') };
const topicList=document.getElementById('topic-list'), customTopicInput=document.getElementById('custom-topic-input'), customTopicBtn=document.getElementById('custom-topic-btn'), selectedTopicLbl=document.getElementById('selected-topic-label'), startBtn=document.getElementById('start-btn');
const arenaTopicEl=document.getElementById('arena-topic'), arenaSideEl=document.getElementById('arena-side'), arenaPersonaEl=document.getElementById('arena-persona'), arenaRoundEl=document.getElementById('arena-round');
const chatWindow=document.getElementById('chat-window'), thinkingIndicator=document.getElementById('thinking-indicator'), argumentInput=document.getElementById('argument-input'), sendBtn=document.getElementById('send-btn');
const hintBtn=document.getElementById('hint-btn'), factcheckBtn=document.getElementById('factcheck-btn'), scoreBtn=document.getElementById('score-btn'), voiceToggleBtn=document.getElementById('voice-toggle-btn');
const scorecardContent=document.getElementById('scorecard-content'), scoreTopicLbl=document.getElementById('score-topic-label'), newDebateBtn=document.getElementById('new-debate-btn');
const infoModal=document.getElementById('info-modal'), modalTitle=document.getElementById('modal-title'), modalBody=document.getElementById('modal-body'), modalIcon=document.getElementById('modal-icon'), modalClose=document.getElementById('modal-close'), modalBackdrop=infoModal.querySelector('.modal-backdrop');
const vsUserSide=document.getElementById('vs-user-side'), vsAiPersona=document.getElementById('vs-ai-persona');
const scoreMeterFill=document.getElementById('score-meter-fill'), scoreLabelAi=document.getElementById('score-label-ai'), scoreLabelUser=document.getElementById('score-label-user');
const micBtn=document.getElementById('mic-btn');

// ── Screens ──
function showScreen(name){ Object.values(screens).forEach(s=>{s.classList.remove('active');s.style.display=''}); const t=screens[name]; t.style.display='flex'; void t.offsetWidth; t.classList.add('active'); }

// ── Topics ──
async function loadTopics(){ try{ const r=await fetch('/api/topics'); const d=await r.json(); d.topics.forEach(topic=>{ const btn=document.createElement('button'); btn.className='topic-btn'; btn.textContent=topic; btn.addEventListener('click',()=>selectTopic(topic,btn)); topicList.appendChild(btn); }); }catch(e){console.error(e);} }
function selectTopic(topic,btn){ document.querySelectorAll('.topic-btn').forEach(b=>b.classList.remove('selected')); btn.classList.add('selected'); state.topic=topic; customTopicInput.value=''; selectedTopicLbl.textContent='✓ Selected: "'+topic+'"'; checkReady(); }
customTopicBtn.addEventListener('click',()=>{ const v=customTopicInput.value.trim(); if(!v)return; document.querySelectorAll('.topic-btn').forEach(b=>b.classList.remove('selected')); state.topic=v; selectedTopicLbl.textContent='✓ Custom: "'+v+'"'; checkReady(); });

// ── Choice Groups ──
function setupGroup(ids,key){ ids.forEach(id=>{ const btn=document.getElementById(id); btn.addEventListener('click',()=>{ ids.forEach(o=>document.getElementById(o).classList.remove('selected')); btn.classList.add('selected'); state[key]=btn.dataset.value; checkReady(); }); }); }
setupGroup(['side-for','side-against'],'userSide');
setupGroup(['persona-aggressive','persona-socratic','persona-academic','persona-roast'],'persona');
setupGroup(['turn-user','turn-ai'],'firstTurn');
function checkReady(){ const ready=state.topic&&state.userSide&&state.persona&&state.firstTurn; startBtn.disabled=!ready; startBtn.querySelector('span').textContent=ready?'Start Debate ⚡':'Complete All Steps'; }

// ── Start ──
startBtn.addEventListener('click',async()=>{ startBtn.disabled=true; startBtn.querySelector('span').textContent='Starting...';
  try{ const r=await fetch('/api/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({topic:state.topic,user_side:state.userSide,persona:state.persona,first_turn:state.firstTurn})}); const d=await r.json(); if(d.error)throw new Error(d.error);
    state.sessionId=d.session_id; state.round=1;
    arenaTopicEl.textContent=d.topic; arenaSideEl.textContent=d.user_side; arenaPersonaEl.textContent=d.persona; arenaRoundEl.textContent=state.round;
    vsUserSide.textContent=d.user_side; vsAiPersona.textContent=d.persona;
    chatWindow.innerHTML=''; showScreen('debate');
    updateScoreMeter(50);
    if(d.ai_opening){appendMessage('ai',d.ai_opening,d.persona);speak(d.ai_opening); if(d.advantage !== undefined) updateScoreMeter(d.advantage);}
    argumentInput.focus();
  }catch(e){alert('Failed: '+e.message);startBtn.disabled=false;startBtn.querySelector('span').textContent='Start Debate ⚡';}
});

// ── Send ──
sendBtn.addEventListener('click',sendArg);
argumentInput.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();sendArg();}});
async function sendArg(){ const t=argumentInput.value.trim(); if(!t||state.isThinking)return; argumentInput.value=''; appendMessage('user',t); setThinking(true);
  try{ const r=await fetch('/api/argue',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({session_id:state.sessionId,argument:t})}); const d=await r.json(); if(d.error)throw new Error(d.error);
    setThinking(false); appendMessage('ai',d.ai_reply,state.persona); speak(d.ai_reply); state.round++; arenaRoundEl.textContent=state.round;
    if(d.advantage !== undefined) updateScoreMeter(d.advantage);
  }catch(e){setThinking(false);appendMessage('info','⚠️ Error: '+e.message,null,'Error');}
}

// ── Hint ──
hintBtn.addEventListener('click',async()=>{ if(state.isThinking)return; setThinking(true);
  try{ const r=await fetch('/api/hint',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({session_id:state.sessionId})}); const d=await r.json(); if(d.error)throw new Error(d.error); setThinking(false); openModal('💡','Hint',d.hint);
  }catch(e){setThinking(false);openModal('⚠️','Error',e.message);}
});

// ── Fact-Check ──
factcheckBtn.addEventListener('click',async()=>{ if(state.isThinking)return; setThinking(true);
  try{ const r=await fetch('/api/factcheck',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({session_id:state.sessionId})}); const d=await r.json(); if(d.error)throw new Error(d.error); setThinking(false); openModal('🔍','Fact-Check Result',d.result);
  }catch(e){setThinking(false);openModal('⚠️','Error',e.message);}
});

// ── Score ──
scoreBtn.addEventListener('click',async()=>{ if(state.isThinking)return; if(!confirm('End the debate and get your scorecard?'))return; setThinking(true);
  try{ const r=await fetch('/api/score',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({session_id:state.sessionId})}); const d=await r.json(); if(d.error)throw new Error(d.error); setThinking(false);
    scoreTopicLbl.textContent='Topic: "'+d.topic+'"'; scorecardContent.textContent=d.scorecard; showScreen('score');
  }catch(e){setThinking(false);alert('Failed: '+e.message);}
});

// ── New Debate ──
newDebateBtn.addEventListener('click',()=>{ state.topic=null;state.userSide=null;state.persona=null;state.firstTurn=null;state.sessionId=null;state.round=1;
  document.querySelectorAll('.topic-btn,.choice-btn').forEach(b=>b.classList.remove('selected')); customTopicInput.value=''; selectedTopicLbl.textContent=''; startBtn.disabled=true; startBtn.querySelector('span').textContent='Complete All Steps'; chatWindow.innerHTML=''; showScreen('setup');
});

// ── Voice ──
voiceToggleBtn.addEventListener('click',()=>{ state.voiceEnabled=!state.voiceEnabled; voiceToggleBtn.textContent=state.voiceEnabled?'🔊':'🔇'; if(!state.voiceEnabled)window.speechSynthesis.cancel(); });
function speak(text){ if(!state.voiceEnabled||!window.speechSynthesis)return; window.speechSynthesis.cancel(); const u=new SpeechSynthesisUtterance(text); u.rate=0.95;u.pitch=0.9; const voices=window.speechSynthesis.getVoices(); const pref=voices.find(v=>v.lang.startsWith('en')&&v.name.toLowerCase().includes('female'))||voices.find(v=>v.lang.startsWith('en')); if(pref)u.voice=pref; window.speechSynthesis.speak(u); }
if(window.speechSynthesis)window.speechSynthesis.onvoiceschanged=()=>{};

// ── Voice Input (Mic) ──
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
if(SpeechRecognition){
  const recognition = new SpeechRecognition();
  recognition.continuous = false; recognition.interimResults = true;
  recognition.onstart = () => { micBtn.classList.add('recording'); };
  recognition.onresult = (e) => {
    let interim='', final='';
    for(let i=e.resultIndex; i<e.results.length; ++i){
      if(e.results[i].isFinal) final += e.results[i][0].transcript;
      else interim += e.results[i][0].transcript;
    }
    argumentInput.value = final || interim;
  };
  recognition.onend = () => { micBtn.classList.remove('recording'); };
  micBtn.addEventListener('click', () => {
    if(micBtn.classList.contains('recording')) recognition.stop();
    else { argumentInput.value=''; recognition.start(); }
  });
} else {
  micBtn.style.display = 'none';
}

// ── Chat Rendering ──
function appendMessage(role,text,label,infoLabel){ const w=document.createElement('div'); w.className='message '+role;
  if(role==='user') w.innerHTML='<div class="message-avatar">🧑</div><div class="message-content"><div class="message-label">You</div><div class="message-bubble">'+esc(text)+'</div></div>';
  else if(role==='ai') w.innerHTML='<div class="message-avatar">🤖</div><div class="message-content"><div class="message-label">AI · '+esc(label||'Debate Partner')+'</div><div class="message-bubble">'+esc(text)+'</div></div>';
  else w.innerHTML='<div class="message-content" style="width:100%"><div class="message-label">'+esc(infoLabel||'Info')+'</div><div class="message-bubble">'+esc(text)+'</div></div>';
  chatWindow.appendChild(w); chatWindow.scrollTop=chatWindow.scrollHeight;
}

// ── Helpers ──
function setThinking(a){ state.isThinking=a; thinkingIndicator.classList.toggle('hidden',!a); sendBtn.disabled=a; argumentInput.disabled=a; if(!a)argumentInput.focus(); if(a)chatWindow.scrollTop=chatWindow.scrollHeight; }
function openModal(icon,title,body){ modalIcon.textContent=icon; modalTitle.textContent=title; modalBody.textContent=body; infoModal.classList.remove('hidden'); }
function closeModal(){infoModal.classList.add('hidden');}
modalClose.addEventListener('click',closeModal); modalBackdrop.addEventListener('click',closeModal); document.addEventListener('keydown',e=>{if(e.key==='Escape')closeModal();});
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}

function updateScoreMeter(adv){
  scoreMeterFill.style.width = Math.max(0, Math.min(100, adv)) + '%';
  scoreLabelAi.classList.toggle('active-ai', adv < 45);
  scoreLabelUser.classList.toggle('active-user', adv > 55);
}

// ── Init ──
loadTopics(); showScreen('setup');
