var API = 'http://localhost:8000';
var quizData = [];

document.getElementById('fileInput').addEventListener('change', function(e) {
  var file = e.target.files[0];
  if (file) startUpload(file);
});

function startUpload(file) {
  document.getElementById('progressArea').style.display = 'block';
  document.getElementById('dropArea').style.display = 'none';
  var fd = new FormData();
  fd.append('file', file);
  fetch(API + '/api/upload', { method: 'POST', body: fd })
    .then(function(r) { return r.json(); })
    .then(function(d) { pollStatus(d.task_id); })
    .catch(function(e) { setStatus('Loi: ' + e.message); });
}

function pollStatus(taskId) {
  fetch(API + '/api/status/' + taskId)
    .then(function(r) { return r.json(); })
    .then(function(d) {
      setStatus(d.status, d.progress);
      if (d.status === 'COMPLETED') { renderAll(d); }
      else if (d.status === 'FAILED') { setStatus('LOI: ' + d.error); }
      else { setTimeout(function() { pollStatus(taskId); }, 3000); }
    });
}

function setStatus(msg, pct) {
  if (pct !== undefined)
    document.getElementById('progressFill').style.width = pct + '%';
  var txt = msg === 'PROCESSING' ? 'Dang xu ly... ' + pct + '%' :
            msg === 'COMPLETED'  ? 'Hoan thanh!' : msg;
  document.getElementById('statusText').textContent = txt;
}

function renderAll(data) {
  document.getElementById('resultSection').style.display = 'block';

  document.getElementById('transcriptPane').innerHTML =
    '<pre class="transcript">' + esc(data.transcript) + '</pre>';

  var s = data.summary;
  var kc = (s.key_concepts || []).map(function(c) {
    return '<div class="concept"><b>' + esc(c.term) + '</b>: ' + esc(c.definition) + '</div>';
  }).join('');
  document.getElementById('summaryPane').innerHTML =
    '<div class="summary">' +
    '<h3>Tom tat nhanh</h3><p>' + esc(s.executive_summary) + '</p>' +
    '<h3>Khai niem chinh</h3>' + kc + '</div>';

  renderQuiz(data.quiz);
}

function renderQuiz(questions) {
  quizData = questions;
  var html = questions.map(function(q, i) {
    var opts = Object.keys(q.options).map(function(k) {
      return '<label class="opt"><input type="radio" name="q' + i +
             '" value="' + k + '"> ' + k + '. ' + esc(q.options[k]) + '</label>';
    }).join('');
    return '<div class="question" id="q' + i + '">' +
           '<p><b>Cau ' + (i+1) + ':</b> ' + esc(q.question) + '</p>' +
           opts +
           '<div class="rationale" id="r' + i + '" style="display:none">' +
           esc(q.rationale) + '</div></div>';
  }).join('');
  html += '<button class="submit-btn" onclick="submitQuiz()">Nop bai</button>';
  document.getElementById('quizPane').innerHTML = html;
}

function submitQuiz() {
  var score = quizData.filter(function(q, i) {
    var sel = document.querySelector('input[name="q' + i + '"]:checked');
    document.getElementById('r' + i).style.display = 'block';
    var ok = sel && sel.value === q.correct;
    document.getElementById('q' + i).style.borderColor = ok ? '#10B981' : '#EF4444';
    return ok;
  }).length;
  alert('Ket qua: ' + score + '/' + quizData.length + ' cau dung');
}

function showTab(name) {
  ['transcript','summary','quiz'].forEach(function(p) {
    document.getElementById(p + 'Pane').style.display = p === name ? 'block' : 'none';
  });
  document.querySelectorAll('.tab').forEach(function(el, i) {
    el.classList.toggle('active', ['transcript','summary','quiz'][i] === name);
  });
}

function esc(s) {
  return String(s)
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}