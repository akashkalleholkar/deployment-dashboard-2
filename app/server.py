from flask import Flask, render_template, request
from datetime import date
from app.config import Config
from app.db import wait_for_db
from app.queries import (
    list_projects,
    list_environments,

    # charts
    deployments_by_day,
    deployments_by_week,
    deployments_by_month,

    # dropdowns
    list_years,
    list_weeks,
    list_months,

    # summary counts
    deployments_by_week_selected,
    deployments_by_month_selected,
    deployments_by_year_selected,
)


def create_server() -> Flask:
    server = Flask(
        __name__,
        template_folder="templates",
        static_folder="static"
    )
    return server


server = create_server()

# Ensure DB is reachable before loading the page
wait_for_db()


@server.route("/", methods=["GET"])
def index():
    # -----------------------------
    # Dropdown data
    # -----------------------------
    projects = list_projects()
    environments = list_environments()

    # -----------------------------
    # Project & Environment filters
    # -----------------------------
    selected_project_id = request.args.get("project_id", "all")
    selected_env_id = request.args.get("environment_id", "all")

    if selected_project_id == "all":
        selected_project_id = None
    else:
        try:
            selected_project_id = int(selected_project_id)
        except ValueError:
            selected_project_id = None

    if selected_env_id == "all":
        selected_env_id = None
    else:
        try:
            selected_env_id = int(selected_env_id)
        except ValueError:
            selected_env_id = None

    # -----------------------------
    # Year / Month / Week dropdowns
    # -----------------------------
    years = list_years()

    today = date.today()
    current_year = today.year
    current_week = int(today.strftime("%G%V"))  # ISO year-week
    current_month = today.month

    selected_year = request.args.get("year", current_year)
    selected_week = request.args.get("week", current_week)
    selected_month = request.args.get("month", current_month)

    try:
        selected_year = int(selected_year)
    except ValueError:
        selected_year = current_year

    try:
        selected_week = int(selected_week)
    except ValueError:
        selected_week = current_week

    try:
        selected_month = int(selected_month)
    except ValueError:
        selected_month = current_month

    weeks = list_weeks(selected_year)
    months = list_months(selected_year)

    # -----------------------------
    # Summary cards (SELECTABLE)
    # -----------------------------
    week_total = deployments_by_week_selected(
        selected_week,
        selected_project_id,
        selected_env_id,
    )

    month_total = deployments_by_month_selected(
        selected_year,
        selected_month,
        selected_project_id,
        selected_env_id,
    )

    year_total = deployments_by_year_selected(
        selected_year,
        selected_project_id,
        selected_env_id,
    )

    # -----------------------------
    # Tables (service-wise data)
    # -----------------------------
    day_rows = deployments_by_day(
        selected_project_id,
        selected_env_id,
        days=30
    )

    week_rows = deployments_by_week(
        selected_project_id,
        selected_env_id,
        weeks=12
    )

    month_rows = deployments_by_month(
        selected_project_id,
        selected_env_id,
        months=12
    )

    # -----------------------------
    # Render UI
    # -----------------------------
    return render_template(
        "index.html",

        # filters
        projects=projects,
        environments=environments,
        selected_project_id=selected_project_id,
        selected_env_id=selected_env_id,

        # summary dropdowns
        years=years,
        weeks=weeks,
        months=months,
        selected_year=selected_year,
        selected_week=selected_week,
        selected_month=selected_month,

        # summary values
        week_total=week_total,
        month_total=month_total,
        year_total=year_total,

        # tables
        day_rows=day_rows,
        week_rows=week_rows,
        month_rows=month_rows,
    )


if __name__ == "__main__":
    server.run(host="0.0.0.0", port=Config.PORT)
