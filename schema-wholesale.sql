-- Wholesale inquiries schema (B2B customer leads)
CREATE TABLE IF NOT EXISTS wholesale_inquiries (
  id              TEXT PRIMARY KEY,
  business_name   TEXT,
  contact_person  TEXT,
  country         TEXT,
  email           TEXT,
  whatsapp        TEXT,
  website         TEXT,
  products        TEXT,
  quantity        TEXT,
  message         TEXT,
  status          TEXT DEFAULT 'new',
  created_at      TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_wholesale_created ON wholesale_inquiries(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_wholesale_status ON wholesale_inquiries(status);
