import { useEffect, useMemo, useRef, useState } from 'react'
import { NavLink, Route, Routes, useLocation, useNavigate, useParams } from 'react-router-dom'
import { t } from './i18n.js'
import { LAST_BATTERY_KEY, LANG_KEY, batteryUrl, extractBatteryId, formatKg, massBalance, shareLink, stageMeta } from './lib.js'
import { QRCodeSVG } from 'qrcode.react'

function Access({ level, lang }) {
  return <span className={`access ${level}`}>{t(lang, `access.${level}`)}</span>
}

function DemoBanner({ lang }) {
  return (
    <div className="demo-banner" role="note">
      <span aria-hidden="true">⚠</span>
      <span>{t(lang, 'demo')}</span>
    </div>
  )
}

function Header({ lang, setLang }) {
  return (
    <header className="header">
      <NavLink to="/" className="brand">
        <div className="brand-mark" aria-hidden="true">
          <img src={`${import.meta.env.BASE_URL}icons/icon-192.png`} alt="" width="36" height="36" />
        </div>
        <div>
          <h1>{t(lang, 'appName')}</h1>
          <small>EVENERGY · {t(lang, 'concept')}</small>
        </div>
      </NavLink>
      <button
        className="lang-toggle"
        type="button"
        aria-label={t(lang, 'langAria')}
        onClick={() => setLang(lang === 'pl' ? 'en' : 'pl')}
      >
        {t(lang, 'lang')}
      </button>
    </header>
  )
}

function BottomNav({ lang, batteryId, onMore }) {
  const { pathname } = useLocation()
  const passportTo = batteryId ? `/b/${batteryId}` : '/'
  const flowTo = batteryId ? `/b/${batteryId}/flow` : '/'
  const reportTo = batteryId ? `/b/${batteryId}/report` : '/report'
  const moreActive = pathname === '/legal' || pathname === '/pilot'
  const cls = (on) => (on ? 'active' : undefined)
  return (
    <nav className="bottom-nav" aria-label="Main">
      <NavLink to="/" end className={() => cls(pathname === '/')}>
        <span className="ico">⌂</span>
        {t(lang, 'nav.home')}
      </NavLink>
      <NavLink to={passportTo} className={() => cls(/^\/b\/[^/]+$/.test(pathname) || pathname.endsWith('/qr'))}>
        <span className="ico">▣</span>
        {t(lang, 'nav.passport')}
      </NavLink>
      <NavLink to={flowTo} className={() => cls(pathname.endsWith('/flow'))}>
        <span className="ico">⟳</span>
        {t(lang, 'nav.flow')}
      </NavLink>
      <NavLink to={reportTo} className={() => cls(pathname.includes('report'))}>
        <span className="ico">▤</span>
        {t(lang, 'nav.report')}
      </NavLink>
      <button type="button" className={cls(moreActive)} onClick={onMore}>
        <span className="ico">☰</span>
        {t(lang, 'nav.more')}
      </button>
    </nav>
  )
}

function MoreSheet({ lang, batteryId, onClose }) {
  const navigate = useNavigate()
  const go = (to) => {
    onClose()
    navigate(to)
  }
  return (
    <>
      <div className="sheet-backdrop" onClick={onClose} />
      <div className="sheet" role="dialog" aria-label={t(lang, 'more.title')}>
        <div className="grab" />
        <h2 style={{ margin: '0 0 10px', fontFamily: 'var(--display)', fontSize: 20 }}>
          {t(lang, 'more.title')}
        </h2>
        <button className="sheet-item" type="button" onClick={() => go('/legal')}>
          <span>
            <strong>{t(lang, 'more.legal')}</strong>
            <small>{t(lang, 'more.legalHint')}</small>
          </span>
          <span>→</span>
        </button>
        <button className="sheet-item" type="button" onClick={() => go('/pilot')}>
          <span>
            <strong>{t(lang, 'more.pilot')}</strong>
            <small>{t(lang, 'more.pilotHint')}</small>
          </span>
          <span>→</span>
        </button>
        <button
          className="sheet-item"
          type="button"
          onClick={() => go(batteryId ? `/b/${batteryId}/qr` : '/')}
        >
          <span>
            <strong>{t(lang, 'more.qr')}</strong>
            <small>{batteryId || t(lang, 'pickFirst')}</small>
          </span>
          <span>→</span>
        </button>
        <div className="sheet-item contact-card" style={{ display: 'block' }}>
          <small>{t(lang, 'more.contact')}</small>
          <strong>Arkadiusz Kwas</strong>
          <small>EVENERGY ARKADIUSZ KWAS</small>
        </div>
        <button className="ghost-btn" type="button" onClick={onClose} style={{ width: '100%' }}>
          {t(lang, 'more.close')}
        </button>
      </div>
    </>
  )
}

function Scanner({ lang, onClose, onResult }) {
  const [error, setError] = useState('')
  const onResultRef = useRef(onResult)
  onResultRef.current = onResult

  useEffect(() => {
    let qr
    let stopped = false
    const start = async () => {
      try {
        const { Html5Qrcode } = await import('html5-qrcode')
        if (stopped) return
        qr = new Html5Qrcode('qr-reader')
        await qr.start(
          { facingMode: 'environment' },
          { fps: 8, qrbox: { width: 240, height: 240 } },
          (text) => {
            if (stopped) return
            stopped = true
            qr.stop().catch(() => {})
            onResultRef.current(text)
          },
        )
      } catch {
        if (!stopped) setError(t(lang, 'scanner.error'))
      }
    }
    start()
    return () => {
      stopped = true
      if (qr) {
        qr.stop().catch(() => {})
        qr.clear().catch(() => {})
      }
    }
  }, [lang])

  return (
    <div className="scanner">
      <header>
        <strong>{t(lang, 'scanner.title')}</strong>
        <button className="ghost-btn" type="button" onClick={onClose}>
          {t(lang, 'scanner.close')}
        </button>
      </header>
      <p className="note">{t(lang, 'scanner.help')}</p>
      <div id="qr-reader" />
      {error ? <p className="error">{error}</p> : null}
    </div>
  )
}

function Home({ lang, data, onSelect }) {
  const [id, setId] = useState('')
  const [err, setErr] = useState('')
  const [scanning, setScanning] = useState(false)
  const navigate = useNavigate()

  const openId = (raw) => {
    const extracted = extractBatteryId(raw)
    const found = data.batteries.find((b) => b.id.toUpperCase() === extracted)
    if (!found) {
      setErr(t(lang, 'home.notFound'))
      return
    }
    setErr('')
    onSelect(found.id)
    navigate(`/b/${found.id}`)
  }

  return (
    <section>
      <p className="kicker">{t(lang, 'home.kicker')}</p>
      <h2 className="hero-title">{t(lang, 'home.title')}</h2>
      <p className="lead">{t(lang, 'home.lead')}</p>
      <button className="scan-btn" type="button" onClick={() => setScanning(true)}>
        {t(lang, 'home.scan')}
        <span>{t(lang, 'home.scanHint')}</span>
      </button>
      <form
        className="manual"
        onSubmit={(e) => {
          e.preventDefault()
          openId(id)
        }}
      >
        <input
          aria-label={t(lang, 'home.manual')}
          placeholder={t(lang, 'home.manualPlaceholder')}
          value={id}
          onChange={(e) => setId(e.target.value)}
          autoCapitalize="characters"
          autoCorrect="off"
        />
        <button type="submit">{t(lang, 'home.open')}</button>
      </form>
      {err ? <p className="error">{err}</p> : null}
      <div className="shortcuts">
        <NavLink to="/legal">
          {t(lang, 'more.legal')}
          <span>PH + EU</span>
        </NavLink>
        <NavLink to="/pilot">
          {t(lang, 'more.pilot')}
          <span>{t(lang, 'pilot.draft')}</span>
        </NavLink>
        <NavLink to={data.batteries[0] ? `/b/${data.batteries[0].id}/report` : '/report'}>
          {t(lang, 'nav.report')}
          <span>DENR-EMB</span>
        </NavLink>
      </div>
      <div className="section-h">
        <h2>{t(lang, 'home.samples')}</h2>
      </div>
      <p className="lead" style={{ marginTop: -6 }}>
        {t(lang, 'home.samplesHint')}
      </p>
      {data.batteries.map((b) => {
        const stage = stageMeta(data, b.currentStage)
        return (
          <button
            key={b.id}
            className="battery-card"
            type="button"
            onClick={() => {
              onSelect(b.id)
              navigate(`/b/${b.id}`)
            }}
          >
            <div className="top">
              <div>
                <strong>{b.id}</strong>
                <div className="meta">
                  {b.general.model} · {b.general.capacityKwh} kWh
                </div>
              </div>
              <span className="pill">{t(lang, `status.${b.status}`)}</span>
            </div>
            <div className="pills">
              <span className="pill teal">{b.general.chemistry}</span>
              <span className="pill">
                {lang === 'pl' ? b.general.categoryLabel.pl : b.general.categoryLabel.en}
              </span>
              <span className="pill copper">
                {lang === 'pl' ? stage?.pl : stage?.en}
              </span>
            </div>
          </button>
        )
      })}
      {scanning ? (
        <Scanner
          lang={lang}
          onClose={() => setScanning(false)}
          onResult={(text) => {
            setScanning(false)
            openId(text)
          }}
        />
      ) : null}
    </section>
  )
}

function NeedBattery({ lang }) {
  const navigate = useNavigate()
  return (
    <div className="empty">
      <p>{t(lang, 'passport.pick')}</p>
      <button className="primary-btn" type="button" onClick={() => navigate('/')}>
        {t(lang, 'nav.home')}
      </button>
    </div>
  )
}

function useBattery(data) {
  const { id } = useParams()
  return data.batteries.find((b) => b.id === id) || null
}

function Passport({ lang, data, toast }) {
  const battery = useBattery(data)
  const navigate = useNavigate()
  if (!battery) return <NeedBattery lang={lang} />
  const g = battery.general
  const url = batteryUrl(battery.id)

  const doShare = async () => {
    const result = await shareLink(`${t(lang, 'appName')} ${battery.id}`, url)
    if (result === 'copied') toast(t(lang, 'passport.copied'))
    if (result === 'fail') toast(t(lang, 'passport.shareFail'))
  }

  return (
    <section>
      <p className="kicker">{t(lang, 'passport.subtitle')}</p>
      <h2 className="hero-title" style={{ fontSize: 24 }}>
        {battery.id}
      </h2>
      <div className="pills" style={{ marginBottom: 12 }}>
        <span className="pill teal">{g.chemistryFull}</span>
        <span className="pill">{lang === 'pl' ? g.categoryLabel.pl : g.categoryLabel.en}</span>
        <span className="pill copper">{t(lang, `status.${battery.status}`)}</span>
      </div>
      <div className="row-btns three">
        <button className="primary-btn" type="button" onClick={() => navigate(`/b/${battery.id}/flow`)}>
          {t(lang, 'passport.seeFlow')}
        </button>
        <button className="primary-btn" type="button" onClick={() => navigate(`/b/${battery.id}/qr`)}>
          {t(lang, 'passport.seeQr')}
        </button>
        <button className="ghost-btn" type="button" onClick={doShare}>
          {t(lang, 'passport.share')}
        </button>
      </div>

      <article className="card">
        <header>
          <h3>{t(lang, 'passport.general')}</h3>
          <Access level="public" lang={lang} />
        </header>
        <dl className="kv">
          <dt>{t(lang, 'passport.uniqueId')}</dt>
          <dd>{g.uniqueId}</dd>
          <dt>{t(lang, 'passport.manufacturer')}</dt>
          <dd>{g.manufacturer}</dd>
          <dt>{t(lang, 'passport.model')}</dt>
          <dd>{g.model}</dd>
          <dt>{t(lang, 'passport.category')}</dt>
          <dd>{lang === 'pl' ? g.categoryLabel.pl : g.categoryLabel.en}</dd>
          <dt>{t(lang, 'passport.chemistry')}</dt>
          <dd>
            {g.chemistry} · {g.chemistryFull}
          </dd>
          <dt>{t(lang, 'passport.weight')}</dt>
          <dd>{formatKg(g.weightKg)}</dd>
          <dt>{t(lang, 'passport.capacity')}</dt>
          <dd>{g.capacityKwh} kWh</dd>
          <dt>{t(lang, 'passport.voltage')}</dt>
          <dd>{g.voltage}</dd>
          <dt>{t(lang, 'passport.made')}</dt>
          <dd>
            {g.manufacturingDate} · {g.manufacturingPlace}
          </dd>
        </dl>
      </article>

      <article className="card">
        <header>
          <h3>{t(lang, 'passport.carbon')}</h3>
          <Access level="public" lang={lang} />
        </header>
        <div className="soh">
          <b>{battery.carbonFootprint.class}</b>
          <span className="note">{t(lang, 'passport.class')}</span>
        </div>
        <p>{battery.carbonFootprint.value}</p>
        <p className="note">
          {lang === 'pl' ? battery.carbonFootprint.declaration : battery.carbonFootprint.declarationEn}
        </p>
      </article>

      <article className="card">
        <header>
          <h3>{t(lang, 'passport.materials')}</h3>
          <Access level="interested" lang={lang} />
        </header>
        <div className="bars">
          {battery.materials.composition.map((row) => (
            <div className="bar-row" key={row.name}>
              <span>{lang === 'pl' ? row.name : row.nameEn}</span>
              <span>{row.pct}%</span>
              <div className="bar">
                <i style={{ width: `${row.pct}%` }} />
              </div>
            </div>
          ))}
        </div>
        <div className="crm" style={{ marginTop: 12 }}>
          {battery.materials.criticalRawMaterials.map((m) => (
            <div key={m.symbol}>
              <b>{m.symbol}</b>
              <span>{m.pct}%</span>
              <span>{m.massG} g</span>
            </div>
          ))}
        </div>
      </article>

      <article className="card">
        <header>
          <h3>{t(lang, 'passport.recycled')}</h3>
          <Access level="public" lang={lang} />
        </header>
        <div className="crm">
          {['cobalt', 'lithium', 'nickel', 'lead'].map((k) => (
            <div key={k}>
              <b>{battery.recycledContent[k]}%</b>
              <span>{k === 'cobalt' ? 'Co' : k === 'lithium' ? 'Li' : k === 'nickel' ? 'Ni' : 'Pb'}</span>
            </div>
          ))}
        </div>
        <p className="note" style={{ marginTop: 10 }}>
          {lang === 'pl' ? battery.recycledContent.note : battery.recycledContent.noteEn}
        </p>
      </article>

      <article className="card">
        <header>
          <h3>{t(lang, 'passport.performance')}</h3>
          <Access level="interested" lang={lang} />
        </header>
        <div className="soh">
          <b>{battery.performance.sohPct}%</b>
          <span className="note">{t(lang, 'passport.soh')}</span>
        </div>
        <dl className="kv">
          <dt>{t(lang, 'passport.rated')}</dt>
          <dd>
            {battery.performance.ratedCapacityKwh} kWh · {battery.performance.ratedCapacityAh} Ah
          </dd>
          <dt>{t(lang, 'passport.cycles')}</dt>
          <dd>
            {battery.performance.cycleCount} / {battery.performance.expectedLifetimeCycles}
          </dd>
          <dt>{t(lang, 'passport.lifetime')}</dt>
          <dd>{battery.performance.expectedLifetimeYears} lat / years</dd>
        </dl>
      </article>

      <article className="card">
        <header>
          <h3>{t(lang, 'passport.diligence')}</h3>
          <Access level="authorities" lang={lang} />
        </header>
        <p className="note">
          {lang === 'pl' ? battery.dueDiligence.summary : battery.dueDiligence.summaryEn}
        </p>
        <ul className="list">
          {battery.dueDiligence.origin.map((o) => (
            <li key={o.material}>
              {o.material}: {o.source}
            </li>
          ))}
        </ul>
      </article>

      <article className="card">
        <header>
          <h3>{t(lang, 'passport.dismantling')}</h3>
          <Access level="interested" lang={lang} />
        </header>
        <p className="note">{battery.dismantling.voltageState}</p>
        <ul className="list">
          {(lang === 'pl' ? battery.dismantling.steps : battery.dismantling.stepsEn).map((s) => (
            <li key={s}>{s}</li>
          ))}
        </ul>
        <p className="note">PPE: {battery.dismantling.ppe}</p>
      </article>

      <article className="card">
        <header>
          <h3>{t(lang, 'passport.eol')}</h3>
          <Access level="public" lang={lang} />
        </header>
        <p>{lang === 'pl' ? battery.endOfLife.collection : battery.endOfLife.collectionEn}</p>
        <div className="pills">
          {battery.endOfLife.framework.map((f) => (
            <span className="pill muted" key={f}>
              {f}
            </span>
          ))}
        </div>
        <p className="note" style={{ marginTop: 8 }}>
          {battery.endOfLife.blackMassNote}
        </p>
      </article>
    </section>
  )
}

function Timeline({ lang, data }) {
  const battery = useBattery(data)
  if (!battery) return <NeedBattery lang={lang} />
  return (
    <section>
      <p className="kicker">{t(lang, 'flow.subtitle')}</p>
      <h2 className="hero-title" style={{ fontSize: 24 }}>
        {t(lang, 'flow.title')}
      </h2>
      <p className="note" style={{ marginBottom: 14 }}>
        {battery.id} · {t(lang, 'flow.frameworks')}: RA 6969 / DAO 2013-22 (M506) · DENR-EMB · Basel
      </p>
      <div className="timeline">
        {battery.lifecycle.map((ev) => {
          const stage = stageMeta(data, ev.stage)
          return (
            <article className={`event ${ev.status}`} key={ev.stage}>
              <div className="pills" style={{ marginTop: 0, marginBottom: 6 }}>
                <span className="pill">{ev.status === 'current' ? t(lang, 'flow.current') : ev.status === 'done' ? t(lang, 'flow.done') : t(lang, 'flow.planned')}</span>
                <span className="pill teal">{formatKg(ev.massKg)}</span>
              </div>
              <p className="stage-name">
                {stage.order}. {lang === 'pl' ? stage.pl : stage.en}
              </p>
              <p className="hint">{lang === 'pl' ? stage.hintPl : stage.hintEn}</p>
              <dl className="kv">
                <dt>Data</dt>
                <dd>{ev.date || '—'}</dd>
                <dt>{t(lang, 'flow.location')}</dt>
                <dd>{ev.location}</dd>
                <dt>{t(lang, 'flow.actor')}</dt>
                <dd>{ev.actor}</dd>
              </dl>
              <p className="note" style={{ marginTop: 8 }}>
                {ev.note}
              </p>
            </article>
          )
        })}
      </div>
      <p className="callout">{t(lang, 'flow.endNote')}</p>
    </section>
  )
}

function QrView({ lang, data, toast }) {
  const battery = useBattery(data)
  if (!battery) return <NeedBattery lang={lang} />
  const url = batteryUrl(battery.id)
  const doShare = async () => {
    const result = await shareLink(`${t(lang, 'appName')} ${battery.id}`, url)
    if (result === 'copied') toast(t(lang, 'passport.copied'))
    if (result === 'fail') toast(t(lang, 'passport.shareFail'))
  }
  return (
    <section>
      <p className="kicker">{t(lang, 'qr.title')}</p>
      <h2 className="hero-title" style={{ fontSize: 24 }}>
        {battery.id}
      </h2>
      <p className="lead">{t(lang, 'qr.hint')}</p>
      <div className="qr-wrap">
        <div className="qr-box">
          <QRCodeSVG value={url} size={240} level="M" />
        </div>
      </div>
      <p className="qr-id">{url.replace(/^https?:\/\//, '')}</p>
      <button className="scan-btn" type="button" onClick={doShare}>
        {t(lang, 'qr.share')}
      </button>
    </section>
  )
}

function ReportView({ lang, data }) {
  const { id } = useParams()
  const battery = data.batteries.find((b) => b.id === id) || data.batteries[0]
  if (!battery) return <NeedBattery lang={lang} />
  const balance = massBalance(battery, data.stages)
  return (
    <section>
      <p className="kicker">{t(lang, 'report.subtitle')}</p>
      <h2 className="hero-title" style={{ fontSize: 24 }}>
        {t(lang, 'report.title')}
      </h2>
      <article className="card">
        <header>
          <h3>{battery.id}</h3>
          <Access level="authorities" lang={lang} />
        </header>
        <dl className="kv">
          <dt>{t(lang, 'report.wasteCode')}</dt>
          <dd>{t(lang, 'report.wasteValue')}</dd>
          <dt>{t(lang, 'legal.ph')}</dt>
          <dd>{t(lang, 'report.law')}</dd>
          <dt>DENR-EMB</dt>
          <dd>{t(lang, 'report.generated')}</dd>
        </dl>
      </article>
      <div className="card" style={{ overflowX: 'auto' }}>
        <table className="table">
          <thead>
            <tr>
              <th>{t(lang, 'report.stage')}</th>
              <th className="num">{t(lang, 'report.in')}</th>
              <th className="num">{t(lang, 'report.out')}</th>
              <th className="num">{t(lang, 'report.delta')}</th>
            </tr>
          </thead>
          <tbody>
            {balance.rows.map((row) => (
              <tr key={row.stage.id}>
                <td>
                  {row.stage.order}. {lang === 'pl' ? row.stage.pl : row.stage.en}
                </td>
                <td className="num">{row.massIn ?? '—'}</td>
                <td className="num">{row.massOut ?? '—'}</td>
                <td className="num">{row.delta ?? '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div className="totals">
          <div>
            <span>{t(lang, 'report.totalIn')}</span>
            <b>{formatKg(balance.totalIn)}</b>
          </div>
          <div>
            <span>{t(lang, 'report.totalOut')}</span>
            <b>{formatKg(balance.totalOut)}</b>
          </div>
        </div>
      </div>
      <p className="callout">{t(lang, 'report.disclaimer')}</p>
      <h3 style={{ fontSize: 14, color: 'var(--muted)', textTransform: 'uppercase' }}>
        {t(lang, 'report.all')}
      </h3>
      {data.batteries.map((b) => {
        const bal = massBalance(b, data.stages)
        return (
          <NavLink key={b.id} to={`/b/${b.id}/report`} className="battery-card">
            <div className="top">
              <strong>{b.id}</strong>
              <span className="pill">{formatKg(bal.totalIn)}</span>
            </div>
            <div className="meta">
              {t(lang, 'report.totalOut')}: {formatKg(bal.totalOut)}
            </div>
          </NavLink>
        )
      })}
    </section>
  )
}

function Legal({ lang }) {
  return (
    <section>
      <p className="kicker">{t(lang, 'legal.demo')}</p>
      <h2 className="hero-title">{t(lang, 'legal.title')}</h2>
      <article className="card legal-block">
        <h3>{t(lang, 'legal.ph')}</h3>
        <ul>
          <li>{t(lang, 'legal.ra6969')}</li>
          <li>{t(lang, 'legal.dao')}</li>
          <li>{t(lang, 'legal.denr')}</li>
          <li>{t(lang, 'legal.basel')}</li>
          <li>{t(lang, 'legal.evida')}</li>
          <li>{t(lang, 'legal.privacy')}</li>
        </ul>
        <p className="callout">{t(lang, 'legal.epr')}</p>
      </article>
      <article className="card legal-block">
        <h3>{t(lang, 'legal.eu')}</h3>
        <ul>
          <li>{t(lang, 'legal.euReg')}</li>
          <li>{t(lang, 'legal.qrDate')}</li>
          <li>{t(lang, 'legal.lmt')}</li>
        </ul>
      </article>
    </section>
  )
}

function Pilot({ lang }) {
  return (
    <section>
      <p className="kicker">{t(lang, 'pilot.draft')}</p>
      <h2 className="hero-title">{t(lang, 'pilot.title')}</h2>
      <p className="lead">{t(lang, 'pilot.lead')}</p>
      {[
        ['p1t', 'p1'],
        ['p2t', 'p2'],
        ['p3t', 'p3'],
      ].map(([title, body], i) => (
        <article className="card phase" key={title}>
          <div className="n">{i + 1}</div>
          <h3 style={{ margin: '0 0 6px', fontFamily: 'var(--display)' }}>{t(lang, `pilot.${title}`)}</h3>
          <p className="note">{t(lang, `pilot.${body}`)}</p>
        </article>
      ))}
      <p className="callout">{t(lang, 'flow.endNote')}</p>
      <article className="card contact-card">
        <small>{t(lang, 'pilot.contact')}</small>
        <h3 style={{ margin: '4px 0', fontFamily: 'var(--display)' }}>Arkadiusz Kwas</h3>
        <p>EVENERGY ARKADIUSZ KWAS</p>
        <p className="note">{t(lang, 'concept')}</p>
      </article>
    </section>
  )
}

export default function App() {
  const [data, setData] = useState(null)
  const [lang, setLangState] = useState(() => localStorage.getItem(LANG_KEY) || 'pl')
  const [batteryId, setBatteryId] = useState(() => localStorage.getItem(LAST_BATTERY_KEY) || '')
  const [more, setMore] = useState(false)
  const [toast, setToast] = useState('')
  const location = useLocation()

  useEffect(() => {
    const url = `${import.meta.env.BASE_URL}data/batteries.json`
    fetch(url)
      .then((r) => r.json())
      .then(setData)
      .catch(() => setData({ batteries: [], stages: [], meta: {} }))
  }, [])

  useEffect(() => {
    document.documentElement.lang = lang
    localStorage.setItem(LANG_KEY, lang)
  }, [lang])

  useEffect(() => {
    const m = location.pathname.match(/^\/b\/([^/]+)/)
    if (m) {
      setBatteryId(m[1])
      localStorage.setItem(LAST_BATTERY_KEY, m[1])
    }
  }, [location.pathname])

  const showToast = (msg) => {
    setToast(msg)
    window.setTimeout(() => setToast(''), 2200)
  }

  const ctx = useMemo(() => data, [data])

  if (!ctx) {
    return (
      <div className="app-shell">
        <p className="note">Ładowanie…</p>
      </div>
    )
  }

  return (
    <div className="app-shell">
      <Header lang={lang} setLang={setLangState} />
      <DemoBanner lang={lang} />
      <Routes>
        <Route
          path="/"
          element={
            <Home
              lang={lang}
              data={ctx}
              onSelect={(id) => {
                setBatteryId(id)
                localStorage.setItem(LAST_BATTERY_KEY, id)
              }}
            />
          }
        />
        <Route path="/b/:id" element={<Passport lang={lang} data={ctx} toast={showToast} />} />
        <Route path="/b/:id/flow" element={<Timeline lang={lang} data={ctx} />} />
        <Route path="/b/:id/qr" element={<QrView lang={lang} data={ctx} toast={showToast} />} />
        <Route path="/b/:id/report" element={<ReportView lang={lang} data={ctx} />} />
        <Route path="/report" element={<ReportView lang={lang} data={ctx} />} />
        <Route path="/legal" element={<Legal lang={lang} />} />
        <Route path="/pilot" element={<Pilot lang={lang} />} />
      </Routes>
      <BottomNav lang={lang} batteryId={batteryId} onMore={() => setMore(true)} />
      {more ? <MoreSheet lang={lang} batteryId={batteryId} onClose={() => setMore(false)} /> : null}
      {toast ? <div className="toast">{toast}</div> : null}
    </div>
  )
}
