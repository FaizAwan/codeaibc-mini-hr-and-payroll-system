-- Reference PostgreSQL schema. Django creates these tables automatically
-- with `python manage.py migrate`. This file is for learning and reviewing.

CREATE TABLE IF NOT EXISTS core_plan (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    price_pkr NUMERIC(10,2) NOT NULL DEFAULT 6000,
    max_employees INTEGER NOT NULL DEFAULT 100,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS core_tenant (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(254) UNIQUE NOT NULL,
    phone VARCHAR(30) NOT NULL DEFAULT '',
    plan_id INTEGER NOT NULL REFERENCES core_plan(id) ON DELETE RESTRICT,
    subscription_expires_at TIMESTAMPTZ NULL,
    is_blocked BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS core_department (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER NOT NULL REFERENCES core_tenant(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    UNIQUE (tenant_id, name)
);
CREATE INDEX IF NOT EXISTS idx_department_tenant ON core_department(tenant_id);

CREATE TABLE IF NOT EXISTS core_employee (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER NOT NULL REFERENCES core_tenant(id) ON DELETE CASCADE,
    department_id INTEGER NULL REFERENCES core_department(id) ON DELETE SET NULL,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(254) NOT NULL,
    phone VARCHAR(30) NOT NULL DEFAULT '',
    job_title VARCHAR(100) NOT NULL DEFAULT '',
    daily_rate_pkr NUMERIC(10,2) NOT NULL DEFAULT 0,
    joined_on DATE NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_employee_tenant ON core_employee(tenant_id);

CREATE TABLE IF NOT EXISTS core_attendance (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER NOT NULL REFERENCES core_tenant(id) ON DELETE CASCADE,
    employee_id INTEGER NOT NULL REFERENCES core_employee(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    status VARCHAR(10) NOT NULL DEFAULT 'present',
    UNIQUE (employee_id, date)
);
CREATE INDEX IF NOT EXISTS idx_attendance_tenant ON core_attendance(tenant_id);

CREATE TABLE IF NOT EXISTS core_leave (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER NOT NULL REFERENCES core_tenant(id) ON DELETE CASCADE,
    employee_id INTEGER NOT NULL REFERENCES core_employee(id) ON DELETE CASCADE,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    reason VARCHAR(255) NOT NULL DEFAULT '',
    status VARCHAR(10) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_leave_tenant ON core_leave(tenant_id);

CREATE TABLE IF NOT EXISTS core_salary (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER NOT NULL REFERENCES core_tenant(id) ON DELETE CASCADE,
    employee_id INTEGER NOT NULL REFERENCES core_employee(id) ON DELETE CASCADE,
    month VARCHAR(7) NOT NULL,
    days_worked NUMERIC(5,2) NOT NULL DEFAULT 0,
    daily_rate_pkr NUMERIC(10,2) NOT NULL DEFAULT 0,
    deductions_pkr NUMERIC(10,2) NOT NULL DEFAULT 0,
    net_pay_pkr NUMERIC(12,2) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (employee_id, month)
);
CREATE INDEX IF NOT EXISTS idx_salary_tenant ON core_salary(tenant_id);