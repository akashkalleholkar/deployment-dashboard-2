from sqlalchemy import text
from app.db import SessionLocal


# -----------------------------
# Dropdown data
# -----------------------------

def list_projects():
    with SessionLocal() as s:
        rows = s.execute(
            text("SELECT id, name FROM projects WHERE active = 1 ORDER BY name")
        ).all()
        return [{"id": r.id, "name": r.name} for r in rows]


def list_environments():
    with SessionLocal() as s:
        rows = s.execute(
            text("SELECT id, name FROM environments ORDER BY name")
        ).all()
        return [{"id": r.id, "name": r.name} for r in rows]


# -----------------------------
# Year / Month / Week dropdowns
# -----------------------------

def list_years():
    sql = """
        SELECT DISTINCT YEAR(deployed_at) AS year
        FROM deployments
        ORDER BY year DESC
    """
    with SessionLocal() as s:
        return [r.year for r in s.execute(text(sql)).all()]


def list_weeks(year):
    sql = """
        SELECT DISTINCT YEARWEEK(deployed_at, 3) AS yw
        FROM deployments
        WHERE YEAR(deployed_at) = :year
        ORDER BY yw DESC
    """
    with SessionLocal() as s:
        return [r.yw for r in s.execute(text(sql), {"year": year}).all()]


def list_months(year):
    sql = """
        SELECT DISTINCT MONTH(deployed_at) AS month
        FROM deployments
        WHERE YEAR(deployed_at) = :year
        ORDER BY month DESC
    """
    with SessionLocal() as s:
        return [r.month for r in s.execute(text(sql), {"year": year}).all()]


# -----------------------------
# Day / Week / Month charts
# -----------------------------

def deployments_by_day(project_id=None, environment_id=None, days=30):
    sql = """
        SELECT
            d,
            SUM(cnt) AS cnt,
            GROUP_CONCAT(CONCAT(service_name, ' (', cnt, ')') SEPARATOR ', ') AS services
        FROM (
            SELECT
                DATE(deployed_at) AS d,
                service_name,
                COUNT(*) AS cnt
            FROM deployments
            WHERE deployed_at >= DATE_SUB(CURDATE(), INTERVAL :days DAY)
    """
    params = {"days": days}

    if project_id:
        sql += " AND project_id = :project_id"
        params["project_id"] = project_id

    if environment_id:
        sql += " AND environment_id = :environment_id"
        params["environment_id"] = environment_id

    sql += """
            GROUP BY DATE(deployed_at), service_name
        ) t
        GROUP BY d
        ORDER BY d ASC
    """

    with SessionLocal() as s:
        return s.execute(text(sql), params).all()


def deployments_by_week(project_id=None, environment_id=None, weeks=12):
    sql = """
        SELECT
            yw,
            SUM(cnt) AS cnt,
            GROUP_CONCAT(CONCAT(service_name, ' (', cnt, ')') SEPARATOR ', ') AS services
        FROM (
            SELECT
                YEARWEEK(deployed_at, 3) AS yw,
                service_name,
                COUNT(*) AS cnt
            FROM deployments
            WHERE deployed_at >= DATE_SUB(CURDATE(), INTERVAL :weeks WEEK)
    """
    params = {"weeks": weeks}

    if project_id:
        sql += " AND project_id = :project_id"
        params["project_id"] = project_id

    if environment_id:
        sql += " AND environment_id = :environment_id"
        params["environment_id"] = environment_id

    sql += """
            GROUP BY YEARWEEK(deployed_at, 3), service_name
        ) t
        GROUP BY yw
        ORDER BY yw ASC
    """

    with SessionLocal() as s:
        return s.execute(text(sql), params).all()


def deployments_by_month(project_id=None, environment_id=None, months=12):
    sql = """
        SELECT
            ym,
            SUM(cnt) AS cnt,
            GROUP_CONCAT(CONCAT(service_name, ' (', cnt, ')') SEPARATOR ', ') AS services
        FROM (
            SELECT
                DATE_FORMAT(deployed_at, '%Y-%m') AS ym,
                service_name,
                COUNT(*) AS cnt
            FROM deployments
            WHERE deployed_at >= DATE_SUB(LAST_DAY(CURDATE()), INTERVAL :months MONTH)
    """
    params = {"months": months}

    if project_id:
        sql += " AND project_id = :project_id"
        params["project_id"] = project_id

    if environment_id:
        sql += " AND environment_id = :environment_id"
        params["environment_id"] = environment_id

    sql += """
            GROUP BY ym, service_name
        ) t
        GROUP BY ym
        ORDER BY ym ASC
    """

    with SessionLocal() as s:
        return s.execute(text(sql), params).all()


# -----------------------------
# Summary boxes (Selectable)
# -----------------------------

def deployments_by_week_selected(yearweek, project_id=None, environment_id=None):
    sql = """
        SELECT COUNT(*) AS cnt
        FROM deployments
        WHERE YEARWEEK(deployed_at, 3) = :yw
    """
    params = {"yw": yearweek}

    if project_id:
        sql += " AND project_id = :project_id"
        params["project_id"] = project_id

    if environment_id:
        sql += " AND environment_id = :environment_id"
        params["environment_id"] = environment_id

    with SessionLocal() as s:
        return s.execute(text(sql), params).scalar() or 0


def deployments_by_month_selected(year, month, project_id=None, environment_id=None):
    sql = """
        SELECT COUNT(*) AS cnt
        FROM deployments
        WHERE YEAR(deployed_at) = :year
          AND MONTH(deployed_at) = :month
    """
    params = {"year": year, "month": month}

    if project_id:
        sql += " AND project_id = :project_id"
        params["project_id"] = project_id

    if environment_id:
        sql += " AND environment_id = :environment_id"
        params["environment_id"] = environment_id

    with SessionLocal() as s:
        return s.execute(text(sql), params).scalar() or 0


def deployments_by_year_selected(year, project_id=None, environment_id=None):
    sql = """
        SELECT COUNT(*) AS cnt
        FROM deployments
        WHERE YEAR(deployed_at) = :year
    """
    params = {"year": year}

    if project_id:
        sql += " AND project_id = :project_id"
        params["project_id"] = project_id

    if environment_id:
        sql += " AND environment_id = :environment_id"
        params["environment_id"] = environment_id

    with SessionLocal() as s:
        return s.execute(text(sql), params).scalar() or 0

