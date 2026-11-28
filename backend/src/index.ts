import { Hono } from 'hono'
import { cors } from 'hono/cors'
import type { Context } from 'hono'
import type { ContentfulStatusCode } from 'hono/utils/http-status'
import openapiSpec from '../openapi.yaml'

const COMPANY_ROLES = [
  'importer',
  'manufacturer',
  'distributor',
  'collector',
  'recycler',
  'processor',
  'transporter',
] as const

const EVENT_TYPES = [
  'import',
  'storage',
  'sale',
  'collection',
  'transport',
  'treatment',
  'recycling',
  'disposal',
  'export',
] as const

type CompanyRole = (typeof COMPANY_ROLES)[number]
type EventType = (typeof EVENT_TYPES)[number]

function nowIso() {
  return new Date().toISOString()
}

function jsonError(c: Context, status: ContentfulStatusCode, error: string, details?: unknown) {
  return c.json({ error, details: details ?? null }, status)
}

function parseJsonObject(raw: unknown, fallback: Record<string, unknown> = {}) {
  if (raw && typeof raw === 'object' && !Array.isArray(raw)) return raw as Record<string, unknown>
  if (typeof raw === 'string') {
    try {
      const v = JSON.parse(raw) as unknown
      if (v && typeof v === 'object' && !Array.isArray(v)) return v as Record<string, unknown>
    } catch {
      return fallback
    }
  }
  return fallback
}

function batteryRow(row: Record<string, unknown>) {
  const { composition_json, ...rest } = row
  return { ...rest, composition: parseJsonObject(composition_json) }
}

const app = new Hono<{ Bindings: Env }>()

app.use('*', cors())

app.onError((err, c) => {
  console.error(JSON.stringify({ level: 'error', msg: err.message }))
  return jsonError(c, 500, 'internal_error')
})

app.get('/', (c) =>
  c.json({
    name: 'battery-passport-api',
    status: 'ok',
    docs: '/openapi.yaml',
    resources: ['/companies', '/batteries', '/events', '/reports/mass-balance'],
  }),
)

app.get('/health', (c) => c.json({ ok: true }))

app.get('/openapi.yaml', () =>
  new Response(openapiSpec, {
    headers: { 'Content-Type': 'application/yaml; charset=utf-8' },
  }),
)

function listWhere(
  filters: { sql: string; binds: unknown[] }[],
  extra = '',
) {
  const clause = filters.length ? `WHERE ${filters.map((f) => f.sql).join(' AND ')}` : ''
  return { clause: `${clause} ${extra}`.trim(), binds: filters.flatMap((f) => f.binds) }
}

app.get('/companies', async (c) => {
  const q = (c.req.query('q') || '').trim()
  const country = (c.req.query('country') || '').trim()
  const role = (c.req.query('role') || '').trim()
  const filters: { sql: string; binds: unknown[] }[] = []
  if (q) {
    filters.push({ sql: '(name LIKE ? OR tax_id LIKE ? OR id LIKE ?)', binds: [`%${q}%`, `%${q}%`, `%${q}%`] })
  }
  if (country) filters.push({ sql: 'country = ?', binds: [country.toUpperCase()] })
  if (role) {
    if (!COMPANY_ROLES.includes(role as CompanyRole)) return jsonError(c, 400, 'invalid_role')
    filters.push({ sql: 'role = ?', binds: [role] })
  }
  const { clause, binds } = listWhere(filters, 'ORDER BY name')
  const { results } = await c.env.DB.prepare(`SELECT * FROM companies ${clause}`).bind(...binds).all()
  return c.json({ items: results })
})

app.get('/companies/:id', async (c) => {
  const row = await c.env.DB.prepare('SELECT * FROM companies WHERE id = ?').bind(c.req.param('id')).first()
  if (!row) return jsonError(c, 404, 'not_found')
  return c.json(row)
})

app.post('/companies', async (c) => {
  const body = await c.req.json().catch(() => null)
  if (!body || typeof body !== 'object') return jsonError(c, 400, 'invalid_json')
  const name = String(body.name || '').trim()
  const country = String(body.country || '').trim().toUpperCase()
  const tax_id = body.tax_id == null ? null : String(body.tax_id).trim()
  const role = String(body.role || '').trim()
  if (!name || !country) return jsonError(c, 400, 'name_and_country_required')
  if (!COMPANY_ROLES.includes(role as CompanyRole)) return jsonError(c, 400, 'invalid_role')
  const id = String(body.id || crypto.randomUUID())
  const ts = nowIso()
  await c.env.DB.prepare(
    'INSERT INTO companies (id, name, country, tax_id, role, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)',
  )
    .bind(id, name, country, tax_id, role, ts, ts)
    .run()
  const row = await c.env.DB.prepare('SELECT * FROM companies WHERE id = ?').bind(id).first()
  return c.json(row, 201)
})

app.put('/companies/:id', async (c) => {
  const id = c.req.param('id')
  const existing = await c.env.DB.prepare('SELECT * FROM companies WHERE id = ?').bind(id).first()
  if (!existing) return jsonError(c, 404, 'not_found')
  const body = await c.req.json().catch(() => null)
  if (!body || typeof body !== 'object') return jsonError(c, 400, 'invalid_json')
  const name = body.name != null ? String(body.name).trim() : String(existing.name)
  const country = body.country != null ? String(body.country).trim().toUpperCase() : String(existing.country)
  const tax_id = body.tax_id === undefined ? existing.tax_id : body.tax_id == null ? null : String(body.tax_id).trim()
  const role = body.role != null ? String(body.role).trim() : String(existing.role)
  if (!COMPANY_ROLES.includes(role as CompanyRole)) return jsonError(c, 400, 'invalid_role')
  await c.env.DB.prepare(
    'UPDATE companies SET name = ?, country = ?, tax_id = ?, role = ?, updated_at = ? WHERE id = ?',
  )
    .bind(name, country, tax_id, role, nowIso(), id)
    .run()
  return c.json(await c.env.DB.prepare('SELECT * FROM companies WHERE id = ?').bind(id).first())
})

app.delete('/companies/:id', async (c) => {
  const id = c.req.param('id')
  const existing = await c.env.DB.prepare('SELECT id FROM companies WHERE id = ?').bind(id).first()
  if (!existing) return jsonError(c, 404, 'not_found')
  await c.env.DB.prepare('DELETE FROM companies WHERE id = ?').bind(id).run()
  return c.body(null, 204)
})

app.get('/batteries', async (c) => {
  const q = (c.req.query('q') || '').trim()
  const category = (c.req.query('category') || '').trim()
  const chemistry = (c.req.query('chemistry') || '').trim()
  const companyId = (c.req.query('placing_on_market_company_id') || '').trim()
  const filters: { sql: string; binds: unknown[] }[] = []
  if (q) {
    filters.push({
      sql: '(id LIKE ? OR manufacturer LIKE ?)',
      binds: [`%${q}%`, `%${q}%`],
    })
  }
  if (category) filters.push({ sql: 'category = ?', binds: [category] })
  if (chemistry) filters.push({ sql: 'chemistry = ?', binds: [chemistry] })
  if (companyId) filters.push({ sql: 'placing_on_market_company_id = ?', binds: [companyId] })
  const { clause, binds } = listWhere(filters, 'ORDER BY id')
  const { results } = await c.env.DB.prepare(`SELECT * FROM batteries ${clause}`).bind(...binds).all()
  return c.json({ items: results.map((r) => batteryRow(r as Record<string, unknown>)) })
})

app.get('/batteries/:id', async (c) => {
  const row = await c.env.DB.prepare('SELECT * FROM batteries WHERE id = ?').bind(c.req.param('id')).first()
  if (!row) return jsonError(c, 404, 'not_found')
  return c.json(batteryRow(row as Record<string, unknown>))
})

app.post('/batteries', async (c) => {
  const body = await c.req.json().catch(() => null)
  if (!body || typeof body !== 'object') return jsonError(c, 400, 'invalid_json')
  const id = String(body.id || '').trim()
  const category = String(body.category || '').trim()
  const chemistry = String(body.chemistry || '').trim()
  const weight_kg = Number(body.weight_kg)
  if (!id || !category || !chemistry || !Number.isFinite(weight_kg)) {
    return jsonError(c, 400, 'id_category_chemistry_weight_required')
  }
  const composition = body.composition ?? {}
  const ts = nowIso()
  await c.env.DB.prepare(
    `INSERT INTO batteries (
      id, category, chemistry, composition_json, capacity_kwh, weight_kg,
      manufacturer, placing_on_market_company_id, placing_on_market_date, created_at, updated_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
  )
    .bind(
      id,
      category,
      chemistry,
      JSON.stringify(composition),
      body.capacity_kwh == null ? null : Number(body.capacity_kwh),
      weight_kg,
      body.manufacturer == null ? null : String(body.manufacturer),
      body.placing_on_market_company_id == null ? null : String(body.placing_on_market_company_id),
      body.placing_on_market_date == null ? null : String(body.placing_on_market_date),
      ts,
      ts,
    )
    .run()
  const row = await c.env.DB.prepare('SELECT * FROM batteries WHERE id = ?').bind(id).first()
  return c.json(batteryRow(row as Record<string, unknown>), 201)
})

app.put('/batteries/:id', async (c) => {
  const id = c.req.param('id')
  const existing = await c.env.DB.prepare('SELECT * FROM batteries WHERE id = ?').bind(id).first<Record<string, unknown>>()
  if (!existing) return jsonError(c, 404, 'not_found')
  const body = await c.req.json().catch(() => null)
  if (!body || typeof body !== 'object') return jsonError(c, 400, 'invalid_json')
  const composition =
    body.composition !== undefined ? JSON.stringify(body.composition) : String(existing.composition_json)
  await c.env.DB.prepare(
    `UPDATE batteries SET
      category = ?, chemistry = ?, composition_json = ?, capacity_kwh = ?, weight_kg = ?,
      manufacturer = ?, placing_on_market_company_id = ?, placing_on_market_date = ?, updated_at = ?
     WHERE id = ?`,
  )
    .bind(
      body.category != null ? String(body.category) : existing.category,
      body.chemistry != null ? String(body.chemistry) : existing.chemistry,
      composition,
      body.capacity_kwh === undefined ? existing.capacity_kwh : body.capacity_kwh,
      body.weight_kg === undefined ? existing.weight_kg : Number(body.weight_kg),
      body.manufacturer === undefined ? existing.manufacturer : body.manufacturer,
      body.placing_on_market_company_id === undefined
        ? existing.placing_on_market_company_id
        : body.placing_on_market_company_id,
      body.placing_on_market_date === undefined ? existing.placing_on_market_date : body.placing_on_market_date,
      nowIso(),
      id,
    )
    .run()
  const row = await c.env.DB.prepare('SELECT * FROM batteries WHERE id = ?').bind(id).first()
  return c.json(batteryRow(row as Record<string, unknown>))
})

app.delete('/batteries/:id', async (c) => {
  const id = c.req.param('id')
  const existing = await c.env.DB.prepare('SELECT id FROM batteries WHERE id = ?').bind(id).first()
  if (!existing) return jsonError(c, 404, 'not_found')
  await c.env.DB.prepare('DELETE FROM lifecycle_events WHERE battery_id = ?').bind(id).run()
  await c.env.DB.prepare('DELETE FROM batteries WHERE id = ?').bind(id).run()
  return c.body(null, 204)
})

app.get('/events', async (c) => {
  const batteryId = (c.req.query('battery_id') || '').trim()
  const type = (c.req.query('type') || '').trim()
  const companyId = (c.req.query('actor_company_id') || '').trim()
  const location = (c.req.query('location') || '').trim()
  const from = (c.req.query('from') || '').trim()
  const to = (c.req.query('to') || '').trim()
  const filters: { sql: string; binds: unknown[] }[] = []
  if (batteryId) filters.push({ sql: 'battery_id = ?', binds: [batteryId] })
  if (type) {
    if (!EVENT_TYPES.includes(type as EventType)) return jsonError(c, 400, 'invalid_event_type')
    filters.push({ sql: 'type = ?', binds: [type] })
  }
  if (companyId) filters.push({ sql: 'actor_company_id = ?', binds: [companyId] })
  if (location) filters.push({ sql: 'location LIKE ?', binds: [`%${location}%`] })
  if (from) filters.push({ sql: 'occurred_at >= ?', binds: [from] })
  if (to) filters.push({ sql: 'occurred_at <= ?', binds: [to] })
  const { clause, binds } = listWhere(filters, 'ORDER BY occurred_at, id')
  const { results } = await c.env.DB.prepare(`SELECT * FROM lifecycle_events ${clause}`).bind(...binds).all()
  return c.json({ items: results })
})

app.get('/events/:id', async (c) => {
  const row = await c.env.DB.prepare('SELECT * FROM lifecycle_events WHERE id = ?').bind(c.req.param('id')).first()
  if (!row) return jsonError(c, 404, 'not_found')
  return c.json(row)
})

app.post('/events', async (c) => {
  const body = await c.req.json().catch(() => null)
  if (!body || typeof body !== 'object') return jsonError(c, 400, 'invalid_json')
  const battery_id = String(body.battery_id || '').trim()
  const type = String(body.type || '').trim()
  const occurred_at = String(body.occurred_at || '').trim()
  if (!battery_id || !occurred_at) return jsonError(c, 400, 'battery_id_and_occurred_at_required')
  if (!EVENT_TYPES.includes(type as EventType)) return jsonError(c, 400, 'invalid_event_type')
  const bat = await c.env.DB.prepare('SELECT id FROM batteries WHERE id = ?').bind(battery_id).first()
  if (!bat) return jsonError(c, 400, 'battery_not_found')
  const id = String(body.id || crypto.randomUUID())
  const ts = nowIso()
  await c.env.DB.prepare(
    `INSERT INTO lifecycle_events (
      id, battery_id, type, location, actor_company_id, mass_kg, occurred_at, document_ref, notes, created_at, updated_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
  )
    .bind(
      id,
      battery_id,
      type,
      body.location == null ? null : String(body.location),
      body.actor_company_id == null ? null : String(body.actor_company_id),
      body.mass_kg == null ? null : Number(body.mass_kg),
      occurred_at,
      body.document_ref == null ? null : String(body.document_ref),
      body.notes == null ? null : String(body.notes),
      ts,
      ts,
    )
    .run()
  return c.json(await c.env.DB.prepare('SELECT * FROM lifecycle_events WHERE id = ?').bind(id).first(), 201)
})

app.put('/events/:id', async (c) => {
  const id = c.req.param('id')
  const existing = await c.env.DB.prepare('SELECT * FROM lifecycle_events WHERE id = ?').bind(id).first<Record<string, unknown>>()
  if (!existing) return jsonError(c, 404, 'not_found')
  const body = await c.req.json().catch(() => null)
  if (!body || typeof body !== 'object') return jsonError(c, 400, 'invalid_json')
  const type = body.type != null ? String(body.type) : String(existing.type)
  if (!EVENT_TYPES.includes(type as EventType)) return jsonError(c, 400, 'invalid_event_type')
  await c.env.DB.prepare(
    `UPDATE lifecycle_events SET
      type = ?, location = ?, actor_company_id = ?, mass_kg = ?, occurred_at = ?, document_ref = ?, notes = ?, updated_at = ?
     WHERE id = ?`,
  )
    .bind(
      type,
      body.location === undefined ? existing.location : body.location,
      body.actor_company_id === undefined ? existing.actor_company_id : body.actor_company_id,
      body.mass_kg === undefined ? existing.mass_kg : body.mass_kg,
      body.occurred_at != null ? String(body.occurred_at) : existing.occurred_at,
      body.document_ref === undefined ? existing.document_ref : body.document_ref,
      body.notes === undefined ? existing.notes : body.notes,
      nowIso(),
      id,
    )
    .run()
  return c.json(await c.env.DB.prepare('SELECT * FROM lifecycle_events WHERE id = ?').bind(id).first())
})

app.delete('/events/:id', async (c) => {
  const id = c.req.param('id')
  const existing = await c.env.DB.prepare('SELECT id FROM lifecycle_events WHERE id = ?').bind(id).first()
  if (!existing) return jsonError(c, 404, 'not_found')
  await c.env.DB.prepare('DELETE FROM lifecycle_events WHERE id = ?').bind(id).run()
  return c.body(null, 204)
})

app.get('/reports/mass-balance', async (c) => {
  const from = (c.req.query('from') || '').trim()
  const to = (c.req.query('to') || '').trim()
  const companyId = (c.req.query('company_id') || '').trim()
  const filters: { sql: string; binds: unknown[] }[] = []
  if (from) filters.push({ sql: 'e.occurred_at >= ?', binds: [from] })
  if (to) filters.push({ sql: 'e.occurred_at <= ?', binds: [to] })
  if (companyId) filters.push({ sql: 'e.actor_company_id = ?', binds: [companyId] })
  const { clause, binds } = listWhere(filters, 'GROUP BY e.type, e.actor_company_id ORDER BY e.type')
  const sql = `
    SELECT e.type, e.actor_company_id AS company_id, c.name AS company_name,
           COUNT(*) AS event_count, ROUND(SUM(COALESCE(e.mass_kg, 0)), 3) AS mass_kg
    FROM lifecycle_events e
    LEFT JOIN companies c ON c.id = e.actor_company_id
    ${clause}
  `
  const { results } = await c.env.DB.prepare(sql).bind(...binds).all()
  return c.json({
    stub: true,
    purpose: 'Szkic bilansu masy (DENR-EMB / BDO). Nie jest zgłoszeniem urzędowym.',
    period: { from: from || null, to: to || null },
    company_id: companyId || null,
    by_type: results,
  })
})

export default app
