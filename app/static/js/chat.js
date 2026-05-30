// Tutor chat: streams answers over SSE, renders Markdown + KaTeX + interactive Desmos
// graphs, shows the model/verification badges, and (for signed-in users) saves the chat.
(function () {
  var root = document.querySelector('[data-chat]');
  if (!root) return;

  var SUBJECT = root.getAttribute('data-subject') || 'math';
  var TOPIC = root.getAttribute('data-topic') || '';
  var SIGNED_IN = root.getAttribute('data-signed-in') === '1';
  var STORE_KEY = 'mathtutor.chat.' + SUBJECT;

  var log = root.querySelector('[data-chat-log]');
  var form = root.querySelector('[data-chat-form]');
  var input = root.querySelector('[data-chat-input]');
  var sendBtn = form.querySelector('button[type=submit]');
  var attachInput = root.querySelector('[data-attach-input]');
  var attachList = root.querySelector('[data-attach-list]');

  var history = [];      // [{role, content}] sent back as context
  var pending = [];      // [{name, media_type, data, kind, previewUrl}] staged uploads
  var serverChatId = null;
  var busy = false;

  var MAX_FILES = 5;
  var MAX_BYTES = 5 * 1024 * 1024;

  // --- persistence (anonymous: localStorage; signed-in: server) ------------------
  function loadLocal() {
    if (SIGNED_IN) return;
    try {
      var saved = JSON.parse(localStorage.getItem(STORE_KEY) || '[]');
      saved.forEach(function (m) {
        history.push(m);
        addBubble(m.role, m.content, m.role === 'assistant' ? { quiet: true } : {});
      });
    } catch (e) {}
  }
  function saveLocal() {
    if (SIGNED_IN) return;
    try { localStorage.setItem(STORE_KEY, JSON.stringify(history.slice(-40))); } catch (e) {}
  }
  function ensureServerChat() {
    if (!SIGNED_IN || serverChatId) return Promise.resolve();
    return fetch('/api/chats', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ subject: SUBJECT })
    }).then(function (r) { return r.json(); }).then(function (d) { serverChatId = d.id; });
  }
  function saveServer(role, content, model) {
    if (!SIGNED_IN || !serverChatId) return;
    fetch('/api/chats/' + serverChatId + '/messages', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ role: role, content: content, model: model || null })
    });
  }

  // --- rendering -----------------------------------------------------------------
  function renderMarkdown(target, text) {
    var html = (window.marked ? window.marked.parse(text) : text);
    if (window.DOMPurify) {
      html = window.DOMPurify.sanitize(html, { ADD_ATTR: ['data-desmos'] });
    }
    target.innerHTML = html;
    // ```desmos blocks -> interactive calculators; ```verify -> hidden.
    target.querySelectorAll('pre > code.language-desmos').forEach(function (code) {
      var div = document.createElement('div');
      div.className = 'desmos-embed';
      div.setAttribute('data-desmos', code.textContent);
      code.parentNode.replaceWith(div);
    });
    target.querySelectorAll('pre > code.language-verify').forEach(function (code) {
      code.parentNode.remove();
    });
    if (window.MathTutorDesmos) window.MathTutorDesmos.renderAll(target);
    if (window.renderMathInElement) {
      window.renderMathInElement(target, { delimiters: window.KATEX_DELIMS, throwOnError: false });
    }
  }

  function addBubble(role, content, opts) {
    opts = opts || {};
    var wrap = document.createElement('div');
    wrap.className = 'msg msg-' + role;
    var meta = document.createElement('div');
    meta.className = 'msg-meta';
    meta.textContent = role === 'user' ? 'You' : 'Tutor';
    var body = document.createElement('div');
    body.className = 'msg-body';
    if (role === 'assistant') {
      if (content) renderMarkdown(body, content); else body.innerHTML = '<span class="typing">…</span>';
    } else {
      body.textContent = content;
    }
    wrap.appendChild(meta);
    wrap.appendChild(body);
    log.appendChild(wrap);
    log.scrollTop = log.scrollHeight;
    return { wrap: wrap, meta: meta, body: body };
  }

  function setBadges(meta, info) {
    meta.innerHTML = 'Tutor ';
    if (info.model) {
      var b = document.createElement('span');
      b.className = 'badge badge-model';
      b.textContent = info.model;
      b.title = info.reason || '';
      meta.appendChild(b);
    }
    if (info.verify) {
      var v = document.createElement('span');
      var cls = info.verify.status === 'verified' ? 'badge-good'
        : (info.verify.status === 'contradiction' ? 'badge-bad' : 'badge-warn');
      v.className = 'badge ' + cls;
      v.textContent = info.verify.status === 'verified' ? 'checked'
        : (info.verify.status === 'contradiction' ? 'check failed' : 'unchecked');
      v.title = info.verify.detail || '';
      meta.appendChild(v);
    }
  }

  function addSources(body, sources) {
    if (!sources || !sources.length) return;
    var box = document.createElement('div');
    box.className = 'sources';
    box.innerHTML = '<strong>Sources</strong>';
    var ol = document.createElement('ol');
    sources.forEach(function (s) {
      var li = document.createElement('li');
      var a = document.createElement('a');
      a.href = s.url; a.target = '_blank'; a.rel = 'noopener';
      a.textContent = s.title || s.url;
      li.appendChild(a);
      ol.appendChild(li);
    });
    box.appendChild(ol);
    body.appendChild(box);
  }

  // --- attachments ----------------------------------------------------------------
  function kindOf(type, name) {
    if (/^image\//.test(type)) return 'image';
    if (type === 'application/pdf' || /\.pdf$/i.test(name)) return 'pdf';
    return 'text';
  }
  function addFiles(fileList) {
    Array.prototype.forEach.call(fileList, function (file) {
      if (pending.length >= MAX_FILES) return;
      if (file.size > MAX_BYTES) {
        alert('"' + file.name + '" is larger than 5 MB and was skipped.');
        return;
      }
      var reader = new FileReader();
      reader.onload = function () {
        var url = reader.result; // data:<mime>;base64,<data>
        var comma = url.indexOf(',');
        var meta = url.slice(5, url.indexOf(';'));
        pending.push({
          name: file.name,
          media_type: file.type || meta || 'application/octet-stream',
          data: url.slice(comma + 1),
          kind: kindOf(file.type, file.name),
          previewUrl: /^image\//.test(file.type) ? url : null
        });
        renderAttachList();
      };
      reader.readAsDataURL(file);
    });
  }
  function renderAttachList() {
    attachList.innerHTML = '';
    attachList.hidden = pending.length === 0;
    pending.forEach(function (a, i) {
      var chip = document.createElement('span');
      chip.className = 'attach-chip';
      if (a.previewUrl) {
        var img = document.createElement('img');
        img.src = a.previewUrl; img.alt = a.name;
        chip.appendChild(img);
      }
      var label = document.createElement('span');
      label.className = 'attach-name';
      label.textContent = a.name;
      chip.appendChild(label);
      var x = document.createElement('button');
      x.type = 'button'; x.className = 'attach-x'; x.setAttribute('aria-label', 'Remove'); x.textContent = '×';
      x.addEventListener('click', function () { pending.splice(i, 1); renderAttachList(); });
      chip.appendChild(x);
      attachList.appendChild(chip);
    });
  }
  function bubbleAttachments(body, atts) {
    if (!atts || !atts.length) return;
    var box = document.createElement('div');
    box.className = 'msg-attach';
    atts.forEach(function (a) {
      if (a.previewUrl) {
        var img = document.createElement('img');
        img.src = a.previewUrl; img.alt = a.name; img.className = 'msg-attach-img';
        box.appendChild(img);
      } else {
        var f = document.createElement('span');
        f.className = 'attach-chip';
        f.textContent = a.name;
        box.appendChild(f);
      }
    });
    body.insertBefore(box, body.firstChild);
  }

  // --- send ----------------------------------------------------------------------
  function send(question, files) {
    files = files || [];
    question = (question || '').trim();
    if (busy || (!question && !files.length)) return;
    busy = true; sendBtn.disabled = true;

    var userBubble = addBubble('user', question || '(see attachment)');
    bubbleAttachments(userBubble.body, files);
    history.push({ role: 'user', content: question });
    saveLocal();
    ensureServerChat().then(function () { saveServer('user', question); });

    var bubble = addBubble('assistant', '');
    var info = { model: null, reason: '', verify: null, sources: [] };
    var acc = '';

    var attachments = files.map(function (a) {
      return { name: a.name, media_type: a.media_type, data: a.data };
    });
    fetch('/api/chat', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        question: question, history: history.slice(0, -1),
        subject: SUBJECT, topic: TOPIC || null, attachments: attachments
      })
    }).then(function (resp) {
      var reader = resp.body.getReader();
      var dec = new TextDecoder();
      var buf = '';
      function pump() {
        return reader.read().then(function (res) {
          if (res.done) return finish();
          buf += dec.decode(res.value, { stream: true });
          var parts = buf.split('\n\n');
          buf = parts.pop();
          parts.forEach(function (chunk) {
            var line = chunk.split('\n').find(function (l) { return l.indexOf('data: ') === 0; });
            if (!line) return;
            var evt;
            try { evt = JSON.parse(line.slice(6)); } catch (e) { return; }
            handle(evt);
          });
          return pump();
        });
      }
      function handle(evt) {
        if (evt.type === 'meta') {
          info.model = evt.model; info.reason = evt.reason; info.sources = evt.sources || [];
          setBadges(bubble.meta, info);
        } else if (evt.type === 'delta') {
          acc += evt.text;
          renderMarkdown(bubble.body, acc);
          log.scrollTop = log.scrollHeight;
        } else if (evt.type === 'done') {
          info.verify = evt.verify || null;
        } else if (evt.type === 'error') {
          acc += (acc ? '\n\n' : '') + '_' + evt.message + '_';
          renderMarkdown(bubble.body, acc);
        }
      }
      return pump();
    }).catch(function () {
      bubble.body.innerHTML = '<div class="notice notice-bad">Network error. Please try again.</div>';
    });

    function finish() {
      setBadges(bubble.meta, info);
      addSources(bubble.body, info.sources);
      if (info.verify && info.verify.status === 'contradiction') {
        var w = document.createElement('div');
        w.className = 'notice notice-bad';
        w.textContent = info.verify.detail;
        bubble.body.appendChild(w);
      }
      if (acc) {
        history.push({ role: 'assistant', content: acc });
        saveLocal();
        saveServer('assistant', acc, info.model);
      }
      busy = false; sendBtn.disabled = false;
      input.focus();
    }
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var q = input.value;
    var files = pending.slice();
    input.value = '';
    pending = [];
    renderAttachList();
    send(q, files);
  });
  attachInput.addEventListener('change', function () {
    addFiles(attachInput.files);
    attachInput.value = '';   // allow re-selecting the same file
  });
  // Enter to send, Shift+Enter for newline.
  input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); }
  });
  // Suggestion chips.
  root.querySelectorAll('[data-suggest]').forEach(function (chip) {
    chip.addEventListener('click', function () { send(chip.getAttribute('data-suggest')); });
  });

  loadLocal();
  input.focus();
})();
