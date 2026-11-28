export const LAST_BATTERY_KEY = 'bp.selected'
export const LANG_KEY = 'bp.lang'

export function batteryUrl(id) {
  const origin = window.location.origin
  const path = import.meta.env.BASE_URL.replace(/\/$/, '')
  return `${origin}${path}/#/b/${encodeURIComponent(id)}`
}

export function extractBatteryId(raw) {
  if (!raw) return ''
  const text = String(raw).trim()
  try {
    const url = new URL(text)
    const hash = url.hash.replace(/^#/, '')
    const m = hash.match(/\/b\/([^/?#]+)/)
    if (m) return decodeURIComponent(m[1])
  } catch {
    /* not a URL */
  }
  const m = text.match(/DEMO-BP-[A-Z0-9-]+/i)
  if (m) return m[0].toUpperCase()
  return text.toUpperCase()
}

export function stageMeta(data, id) {
  return data.stages.find((s) => s.id === id)
}

export function massBalance(battery, stages) {
  const events = battery.lifecycle || []
  const rows = stages.map((stage, i) => {
    const ev = events.find((e) => e.stage === stage.id)
    const next = events.find((e) => e.stage === stages[i + 1]?.id)
    const massIn = ev?.massKgIn ?? ev?.massKg ?? null
    const massOut = ev?.massKgOut ?? next?.massKg ?? ev?.massKg ?? null
    return {
      stage,
      event: ev,
      massIn,
      massOut,
      delta:
        massIn != null && massOut != null ? Number((massIn - massOut).toFixed(1)) : null,
    }
  })
  const intakes = rows.map((r) => r.massIn).filter((n) => n != null)
  const lastOut = [...rows].reverse().find((r) => r.massOut != null)?.massOut ?? null
  return {
    rows,
    totalIn: intakes[0] ?? null,
    totalOut: lastOut,
  }
}

export function formatKg(n) {
  if (n == null || Number.isNaN(n)) return '—'
  return `${Number(n).toLocaleString(undefined, { maximumFractionDigits: 1 })} kg`
}

export async function shareLink(title, url) {
  if (navigator.share) {
    try {
      await navigator.share({ title, url, text: title })
      return 'shared'
    } catch (err) {
      if (err?.name === 'AbortError') return 'aborted'
    }
  }
  try {
    await navigator.clipboard.writeText(url)
    return 'copied'
  } catch {
    return 'fail'
  }
}
