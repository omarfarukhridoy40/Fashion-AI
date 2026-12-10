// C-5 / ARC-3: the questionnaire steps, moved out of skin_form.html so it caches.
// I18N-1: text through Django's JavaScript catalogue (/jsi18n/), English when it isn't loaded.
// Wrapped in a function so `_` and the rest never become page globals (review: no clash with other scripts).
(function () {
const _ = window.gettext || (text => text);
const _fmt = (text, values) => text.replace(/%\((\w+)\)s/g, (match, key) => (key in values ? String(values[key]) : match));
// Every step in the page, camera check first; a mode picks which ones run.
const TOTAL = 12;   // SG-1: the goals step moved to the result page
const allSteps = Array.from(document.querySelectorAll('.step'));

const stepMeta = [
  {label:_('Camera check')},
  {label:_('After wash')},   {label:_('After hours')},  {label:_('Texture')},
  {label:_('Concerns')},     {label:_('Your words')},   {label:_('Sensitivity')},
  {label:_('Age group')},    {label:_('Routine')},       {label:_('Dark marks')},
  {label:_('Sun exposure')}, {label:_('Pregnancy & breastfeeding')},
];

// FC-1: camera + 3 questions asks after-wash feel, reactions and age, plus the optional pregnancy question.
// CAM-1 (decision 2): when the photo shows no shine, camera mode also asks the
// after-hours question (step 2): a camera can't see dryness.
function cameraNoShine(){
  const f = document.querySelector('input[name="camera_oiliness"]');
  return !!f && f.value === 'none';
}
const MODE_STEPS = {
  quiz:   n => n !== 'camera',
  camera: n => ['camera', '1', '6', '7', '12'].includes(n) || (n === '2' && cameraNoShine()),
  both:   () => true,
};

// CAM-1: privacy-safe drop-off counts. Only the step name is sent, once per
// step per page view, with no cookies; the server keeps a daily total per step.
const seenSteps = new Set();
function countStep(name){
  if(seenSteps.has(name) || !window.fetch) return;
  seenSteps.add(name);
  const url = document.getElementById('form').dataset.stepCountUrl;
  if(!url) return;
  fetch(url, {method: 'POST', credentials: 'omit', keepalive: true,
    headers: {'Content-Type': 'application/json'}, body: JSON.stringify({step: name})}).catch(() => {});
}

let steps = [];
let cur = 0;

function cameraStepActive(){ return steps[cur] && steps[cur].dataset.step === 'camera'; }

function updateUI(){
  const total = steps.length;
  const pct = ((cur+1)/total)*100;
  document.getElementById('progFill').style.width = pct+'%';
  document.getElementById('progLabel').textContent = _fmt(_('Step %(n)s of %(total)s'), {n: cur + 1, total: total});
  document.getElementById('progCount').textContent = stepMeta[allSteps.indexOf(steps[cur])].label;
  document.getElementById('backBtn').style.visibility = cur > 0 ? 'visible' : 'hidden';
}

function showStep(i){
  allSteps.forEach(s => s.classList.remove('active'));
  cur = i;
  steps[cur].classList.add('active');
  updateUI();
  countStep(steps[cur].dataset.step);
  const last = cur === steps.length - 1;
  document.getElementById('nextBtn').style.display = last ? 'none' : 'inline-block';
  document.getElementById('submitBtn').style.display = last ? 'inline-block' : 'none';
  document.getElementById('consentBox').style.display = last ? '' : 'none';
  if(window.FaceCapture){ cameraStepActive() ? FaceCapture.start() : FaceCapture.stop(); }
}

function setMode(mode){
  if(!Object.prototype.hasOwnProperty.call(MODE_STEPS, mode)) return;
  document.getElementById('captureMode').value = mode;
  if(mode === 'quiz'){
    // No camera: no camera readings either.
    document.querySelectorAll('input[name^="camera_"]').forEach(i => { i.value = ''; });
  }
  steps = allSteps.filter(s => MODE_STEPS[mode](s.dataset.step));
  document.getElementById('modeScreen').style.display = 'none';
  document.getElementById('form').style.display = '';
  document.getElementById('progWrap').style.display = '';
  document.getElementById('errMsg').classList.remove('show');
  showStep(0);
}

function backToStart(){
  if(window.FaceCapture) FaceCapture.stop();
  document.getElementById('form').style.display = 'none';
  document.getElementById('progWrap').style.display = 'none';
  document.getElementById('modeScreen').style.display = '';
}

document.querySelectorAll('[data-mode]').forEach(b => b.addEventListener('click', () => setMode(b.dataset.mode)));

function validate(){
  const step = steps[cur];
  const req  = step.dataset.required;
  if(req === 'none') return true;

  if(req === 'camera'){
    return !!(window.FaceCapture && FaceCapture.hasResult());
  }
  if(req === 'radio'){
    const name = step.dataset.name;
    return !!document.querySelector(`input[name="${name}"]:checked`);
  }
  if(req === 'double'){
    const names = step.dataset.names.split(',');
    return names.every(n => document.querySelector(`input[name="${n}"]:checked`));
  }
  if(req === 'concern'){
    // Valid if: at least 1 concern selected OR "none" selected
    const anyChecked = document.querySelectorAll('input[name="concerns"]:checked').length > 0;
    return anyChecked;
  }
  return true;
}

function next(){
  const errEl = document.getElementById('errMsg');
  if(!validate()){
    if(cameraStepActive()){
      errEl.textContent = _('Take a photo first, or tap “Answer questions instead”.');
      document.getElementById('camSkip').focus();
    } else {
      errEl.textContent = _('Please make a selection to continue.');
    }
    errEl.classList.add('show');
    return;
  }
  errEl.classList.remove('show');

  // After age step (step 7) — show/hide aging option
  if(steps[cur].dataset.step === '7'){
    const ag = document.querySelector('input[name="age_group"]:checked');
    const showAging = ag && ['adult_28_35','adult_35_plus'].includes(ag.value);
    document.getElementById('aging-opt').style.display = showAging ? '' : 'none';
    // A hidden "aging" box must not stay ticked (e.g. after changing the age to "Prefer not to say").
    if(!showAging) document.getElementById('c9').checked = false;
  }

  // CAM-1: the camera result decides whether the after-hours question is asked.
  if(cameraStepActive()){
    const mode = document.getElementById('captureMode').value;
    steps = allSteps.filter(s => MODE_STEPS[mode](s.dataset.step));
    // A retake that now shows shine drops step 2: an earlier after-hours answer must not be sent.
    if(mode === 'camera' && !cameraNoShine()){
      document.querySelectorAll('input[name="after_hours"]').forEach(r => { r.checked = false; });
    }
  }

  if(cur < steps.length - 1) showStep(cur + 1);
}

function prev(){
  if(cur === 0) return;
  document.getElementById('errMsg').classList.remove('show');
  showStep(cur - 1);
}

// ?mode=quiz|camera|both skips the start screen (links from the dashboard or the app).
const presetMode = new URLSearchParams(window.location.search).get('mode');
if(presetMode) setMode(presetMode);

// S-10: the analysis needs the consent box (the server checks it too).
document.getElementById('form').addEventListener('submit', function(e){
  if(!document.getElementById('consent').checked){
    e.preventDefault();
    const errEl = document.getElementById('errMsg');
    errEl.textContent = _('Please tick the consent box to see your result.');
    errEl.classList.add('show');
  }
});

// ── Concern logic — max 3, none is mutually exclusive ──────────────────────
const cbs     = document.querySelectorAll('input[name="concerns"]');
const cNone   = document.getElementById('c_none');
const cCount  = document.getElementById('cCount');
const cHint   = document.getElementById('cHint');
const nonOpt  = document.getElementById('none-opt');

function updateConcernState(){
  const allChecked = Array.from(document.querySelectorAll('input[name="concerns"]:checked'));
  const noneSelected = cNone && cNone.checked;
  const concernsSelected = allChecked.filter(c => c.value !== 'none');
  const count = concernsSelected.length;

  cCount.textContent = noneSelected ? '0' : count;

  if(noneSelected){
    // Disable all concern checkboxes
    cbs.forEach(c => {
      if(c.value !== 'none'){
        c.disabled = true;
        c.checked  = false;
        c.closest('.opt').style.opacity = '.35';
      }
    });
    cHint.textContent = _('Great — we\'ll build a prevention routine based on your skin type.');
  } else if(count >= 3){
    // Max 3 reached — disable unselected
    cbs.forEach(c => {
      if(!c.checked && c.value !== 'none'){
        c.disabled = true;
        c.closest('.opt').style.opacity = '.4';
      }
    });
    // Disable the none option too
    if(cNone){ cNone.disabled = true; nonOpt.style.opacity = '.4'; }
    cHint.textContent = _('Maximum 3 selected.');
  } else {
    // Reset all
    cbs.forEach(c => {
      c.disabled = false;
      c.closest('.opt').style.opacity = '1';
    });
    cHint.textContent = '';
  }
}

cbs.forEach(cb => {
  cb.addEventListener('change', () => {
    // If user selects a concern while none is checked, uncheck none
    if(cb.value !== 'none' && cb.checked && cNone && cNone.checked){
      cNone.checked = false;
    }
    // If user selects none, uncheck everything else
    if(cb.value === 'none' && cb.checked){
      cbs.forEach(c => { if(c.value !== 'none'){ c.checked = false; } });
    }
    updateConcernState();
  });
});


// ARC-3: handlers wired here, not in onclick attributes (CSP: no inline script).
document.getElementById('camSkip').addEventListener('click', () => setMode('quiz'));
document.getElementById('changeStart').addEventListener('click', backToStart);
document.getElementById('backBtn').addEventListener('click', prev);
document.getElementById('nextBtn').addEventListener('click', next);
})();
