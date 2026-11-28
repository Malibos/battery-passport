(function (global) {
  'use strict'

  var I18N = {}
  var batteriesData = { batteries: [], stages: [] }
  var readyResolve
  var ready = new Promise(function (res) {
    readyResolve = res
  })

  function get(obj, path) {
    var parts = String(path).split('.')
    var n = obj
    for (var i = 0; i < parts.length; i++) {
      if (n == null) return undefined
      n = n[parts[i]]
    }
    return n
  }

  function t(path, vars) {
    var n = get(I18N, path)
    if (typeof n !== 'string') return path
    if (vars) {
      Object.keys(vars).forEach(function (k) {
        n = n.split('{' + k + '}').join(vars[k])
      })
    }
    return n
  }

  function applyI18n(root) {
    var scope = root || document
    ;[].forEach.call(scope.querySelectorAll('[data-i18n]'), function (el) {
      var val = get(I18N, el.getAttribute('data-i18n'))
      if (typeof val !== 'string') return
      if (el.hasAttribute('data-i18n-html')) el.innerHTML = val
      else el.textContent = val
    })
    ;[].forEach.call(scope.querySelectorAll('[data-i18n-aria]'), function (el) {
      el.setAttribute('aria-label', t(el.getAttribute('data-i18n-aria')))
    })
    ;[].forEach.call(scope.querySelectorAll('[data-i18n-placeholder]'), function (el) {
      el.setAttribute('placeholder', t(el.getAttribute('data-i18n-placeholder')))
    })
  }

  function optLabel(value) {
    return t('opts.' + value) === 'opts.' + value ? value : t('opts.' + value)
  }

  function localizeSteps(STEPS) {
    STEPS.forEach(function (st) {
      st.role = t('app.steps.' + st.id + '.role')
      st.short = t('app.steps.' + st.id + '.short')
      st.title = t('app.steps.' + st.id + '.title')
      st.who = t('app.steps.' + st.id + '.who')
      st.f.forEach(function (f) {
        f.l = t('app.steps.' + st.id + '.fields.' + f.k)
      })
    })
  }

  function localizeAssistant(ctx) {
    var roles = get(I18N, 'assistant.roles') || []
    var old = ctx.ROLES ? ctx.ROLES.slice() : []
    ctx.ROLES = roles
    var map = {}
    old.forEach(function (o, i) {
      map[o] = roles[i] || o
    })
    if (ctx.AS && ctx.AS.role && map[ctx.AS.role]) ctx.AS.role = map[ctx.AS.role]
    var rstep = {}
    roles.forEach(function (r, i) {
      rstep[r] = i === roles.length - 1 ? -1 : i
    })
    ctx.RSTEP = rstep
    ctx.INTRO = get(I18N, 'assistant.intro') || {}
    ctx.DOCS = get(I18N, 'assistant.docs') || {}
    ctx.CPTS = get(I18N, 'assistant.cpts') || ctx.CPTS
    ctx.LV = get(I18N, 'levels') || ctx.LV
  }

  function stageName(id) {
    var s = (batteriesData.stages || []).find(function (x) {
      return x.id === id
    })
    return s ? s.pl : id
  }

  function appBase() {
    var path = location.pathname.replace(/\/index\.html$/, '/')
    if (!/\/$/.test(path)) path += '/'
    return path + 'app/'
  }

  function extractBatteryId(raw) {
    if (!raw) return ''
    var text = String(raw).trim()
    try {
      var url = new URL(text)
      var hash = (url.hash || '').replace(/^#/, '')
      var m = hash.match(/\/b\/([^/?#]+)/)
      if (m) return decodeURIComponent(m[1])
    } catch (e) {
      /* not a URL */
    }
    var m2 = text.match(/DEMO-BP-[A-Z0-9-]+/i)
    if (m2) return m2[0].toUpperCase()
    return text.toUpperCase()
  }

  function findBattery(id) {
    var up = String(id || '').toUpperCase()
    return (batteriesData.batteries || []).find(function (b) {
      return b.id.toUpperCase() === up
    })
  }

  var qrInstance = null

  function stopQr() {
    if (!qrInstance) return
    var q = qrInstance
    qrInstance = null
    q.stop().catch(function () {})
    q.clear().catch(function () {})
  }

  function openQr() {
    var ov = document.getElementById('qrOverlay')
    if (!ov) return
    ov.hidden = false
    document.body.classList.add('ov-open')
    var err = document.getElementById('qrErr')
    if (err) err.textContent = ''
    stopQr()
    if (typeof Html5Qrcode === 'undefined') {
      if (err) err.textContent = t('qr.error')
      return
    }
    try {
      qrInstance = new Html5Qrcode('qrReader')
      qrInstance
        .start(
          { facingMode: 'environment' },
          { fps: 8, qrbox: { width: 220, height: 220 } },
          function (text) {
            openBatteryByRaw(text)
          },
        )
        .catch(function () {
          if (err) err.textContent = t('qr.error')
        })
    } catch (e) {
      if (err) err.textContent = t('qr.error')
    }
  }

  function closeQr() {
    stopQr()
    var ov = document.getElementById('qrOverlay')
    if (ov) ov.hidden = true
    if (document.getElementById('batOverlay') && document.getElementById('batOverlay').hidden) {
      document.body.classList.remove('ov-open')
    }
  }

  function openBatteryByRaw(raw) {
    var id = extractBatteryId(raw)
    var b = findBattery(id)
    var err = document.getElementById('qrErr')
    if (!b) {
      if (err) err.textContent = t('qr.notFound')
      return
    }
    closeQr()
    showBattery(b)
  }

  function showBattery(b) {
    var ov = document.getElementById('batOverlay')
    var body = document.getElementById('batBody')
    if (!ov || !body) return
    var g = b.general || {}
    var st = stageName(b.currentStage)
    var status = t('battery.status.' + b.status)
    var url = location.origin + appBase() + '#/b/' + encodeURIComponent(b.id)
    body.innerHTML =
      '<div class="kicker">' +
      escapeHtml(g.chemistryFull || g.chemistry || '') +
      '</div><h2>' +
      escapeHtml(b.id) +
      '</h2><p class="lead">' +
      escapeHtml(g.model || '') +
      ' · ' +
      escapeHtml(String(g.capacityKwh || '')) +
      ' kWh</p><div class="legend"><span>' +
      escapeHtml(status) +
      '</span><span>' +
      escapeHtml((g.categoryLabel && g.categoryLabel.pl) || g.category || '') +
      '</span></div><div class="gcard"><div><b>' +
      t('battery.weight') +
      '</b><div class="tx">' +
      escapeHtml(String(g.weightKg)) +
      ' kg</div></div></div><div class="gcard"><div><b>' +
      t('battery.stage') +
      '</b><div class="tx">' +
      escapeHtml(st) +
      '</div></div></div><div class="btnrow"><a class="btn or" href="' +
      url +
      '">' +
      t('battery.openFull') +
      '</a></div>'
    ov.hidden = false
    document.body.classList.add('ov-open')
  }

  function escapeHtml(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]
    })
  }

  function renderSampleCards() {
    var box = document.getElementById('sampleList')
    if (!box) return
    box.innerHTML = ''
    ;(batteriesData.batteries || []).forEach(function (b) {
      var g = b.general || {}
      var btn = document.createElement('button')
      btn.type = 'button'
      btn.className = 'gcard bat-card'
      btn.innerHTML =
        '<div><b>' +
        escapeHtml(b.id) +
        '</b><div class="tx">' +
        escapeHtml(g.model || '') +
        ' · ' +
        escapeHtml(String(g.capacityKwh || '')) +
        ' kWh · ' +
        escapeHtml(t('battery.status.' + b.status)) +
        '</div></div>'
      btn.onclick = function () {
        showBattery(b)
      }
      box.appendChild(btn)
    })
  }

  function initExtras() {
    applyI18n()
    renderSampleCards()
    var scan = document.getElementById('ctaScan')
    if (scan) scan.onclick = openQr
    var slideScan = document.getElementById('slideScan')
    if (slideScan) slideScan.onclick = openQr
    var qx = document.getElementById('qrX')
    if (qx) qx.onclick = closeQr
    var bx = document.getElementById('batX')
    if (bx)
      bx.onclick = function () {
        document.getElementById('batOverlay').hidden = true
        document.body.classList.remove('ov-open')
      }
    var qGo = document.getElementById('qrGo')
    if (qGo)
      qGo.onclick = function () {
        openBatteryByRaw(document.getElementById('qrManual').value)
      }
    var qIn = document.getElementById('qrManual')
    if (qIn)
      qIn.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') openBatteryByRaw(qIn.value)
      })
  }

  function loadJson(url) {
    return fetch(url).then(function (r) {
      if (!r.ok) throw new Error(url)
      return r.json()
    })
  }

  Promise.all([loadJson('i18n/pl.json'), loadJson('data/batteries.json').catch(function () {
    return { batteries: [], stages: [] }
  })])
    .then(function (pair) {
      I18N = pair[0]
      batteriesData = pair[1]
      document.documentElement.lang = 'pl'
      if (I18N.meta && I18N.meta.title) document.title = I18N.meta.title
      applyI18n()
      readyResolve()
    })
    .catch(function (err) {
      console.error(err)
      readyResolve()
    })

  global.BFPH = {
    ready: ready,
    t: t,
    get: function (path) {
      return get(I18N, path)
    },
    applyI18n: applyI18n,
    optLabel: optLabel,
    localizeSteps: localizeSteps,
    localizeAssistant: localizeAssistant,
    initExtras: initExtras,
    openQr: openQr,
  }
})(window)
