"""MANA Vahanamitra Admin Panel
Built with Flask, Responsive Layout, Dark/Light Mode, Animated Collapsible Navigation.
"""

from __future__ import annotations

import os
from datetime import datetime
from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)

from data.mock_data import store

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "mana-vahanamitra-admin-secure-key-2026")


@app.context_processor
def inject_global_metrics():
    return {
        "total_users_count": len(store.users),
        "total_vehicles_count": len(store.vehicles),
        "current_year": datetime.now().year,
    }


# ============================================================
# 1. DASHBOARD
# ============================================================
@app.route("/")
@app.route("/dashboard")
def dashboard():
    total_users = len(store.users)
    total_vehicles = len(store.vehicles)
    total_revenue = sum(p["amount"] for p in store.payments if p["status"] == "Success")
    total_sos = len(store.notifications)

    stats = {
        "total_users": total_users,
        "total_vehicles": total_vehicles,
        "total_revenue": total_revenue,
        "total_sos": total_sos,
    }

    recent_notifications = store.notifications[:5]
    recent_feedback = store.feedback[:4]

    return render_template(
        "dashboard.html",
        active_page="dashboard",
        stats=stats,
        recent_notifications=recent_notifications,
        recent_feedback=recent_feedback,
    )


# ============================================================
# 2. USERS
# ============================================================
@app.route("/users")
def users():
    user_vehicles_map = {str(u["id"]): store.get_user_vehicles(u["id"]) for u in store.users}

    return render_template(
        "users.html",
        active_page="users",
        users=store.users,
        user_vehicles=user_vehicles_map,
    )


# ============================================================
# 3. VEHICLES
# ============================================================
@app.route("/vehicles")
def vehicles():
    vehicles_by_id = {str(v["id"]): v for v in store.vehicles}
    users_by_id = {str(u["id"]): u for u in store.users}

    return render_template(
        "vehicles.html",
        active_page="vehicles",
        vehicles=store.vehicles,
        vehicles_by_id=vehicles_by_id,
        users_by_id=users_by_id,
    )


# ============================================================
# 4. APP FEEDBACK
# ============================================================
@app.route("/feedback")
def feedback():
    return render_template(
        "feedback.html",
        active_page="feedback",
        feedback_list=store.feedback,
    )


# ============================================================
# 5. ADVERTISEMENTS
# ============================================================
@app.route("/ads")
def ads():
    return render_template(
        "ads.html",
        active_page="ads",
        ads=store.ads,
    )


@app.route("/ads/save", methods=["POST"])
def save_ad():
    ad_id = request.form.get("ad_id", "").strip()
    title = request.form.get("title", "").strip()
    media_type = request.form.get("media_type", "Image")
    placement = request.form.get("placement", "Home Banner Top")
    media_url = request.form.get("media_url", "/static/media/ad_monsoon.svg")
    status = request.form.get("status", "Active")

    if ad_id:
        target_id = int(ad_id)
        for ad in store.ads:
            if ad["id"] == target_id:
                ad["title"] = title
                ad["media_type"] = media_type
                ad["placement"] = placement
                ad["media_url"] = media_url
                ad["status"] = status
                flash(f"Advertisement '{title}' updated successfully!", "success")
                break
    else:
        new_id = max((ad["id"] for ad in store.ads), default=0) + 1
        new_ad = {
            "id": new_id,
            "title": title,
            "media_type": media_type,
            "media_url": media_url,
            "placement": placement,
            "status": status,
            "clicks": 0,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        if media_type == "Video":
            new_ad["duration"] = "00:30"
            new_ad["video_preview"] = True
        store.ads.insert(0, new_ad)
        flash(f"New advertisement '{title}' created successfully!", "success")

    return redirect(url_for("ads"))


@app.route("/ads/delete/<int:ad_id>", methods=["POST"])
def delete_ad(ad_id: int):
    store.ads = [ad for ad in store.ads if ad["id"] != ad_id]
    flash("Advertisement deleted successfully.", "info")
    return redirect(url_for("ads"))


# ============================================================
# 6. EMPLOYEES
# ============================================================
@app.route("/employees")
def employees():
    return render_template(
        "employees.html",
        active_page="employees",
        employees=store.employees,
    )


@app.route("/employees/save", methods=["POST"])
def save_employee():
    emp_id = request.form.get("emp_id", "").strip()
    emp_code = request.form.get("emp_code", "").strip()
    name = request.form.get("name", "").strip()
    number = request.form.get("number", "").strip()
    mail = request.form.get("mail", "").strip()
    password = request.form.get("password", "").strip()
    role = request.form.get("role", "Support Executive")

    if emp_id:
        target_id = int(emp_id)
        for emp in store.employees:
            if emp["id"] == target_id:
                emp["emp_code"] = emp_code
                emp["name"] = name
                emp["number"] = number
                emp["mail"] = mail
                emp["password"] = password
                emp["role"] = role
                flash(f"Employee '{name}' updated successfully!", "success")
                break
    else:
        new_id = max((e["id"] for e in store.employees), default=0) + 1
        new_emp = {
            "id": new_id,
            "emp_code": emp_code,
            "name": name,
            "number": number,
            "mail": mail,
            "password": password,
            "role": role,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        store.employees.append(new_emp)
        flash(f"Employee '{name}' ({emp_code}) added successfully!", "success")

    return redirect(url_for("employees"))


@app.route("/employees/delete/<int:emp_id>", methods=["POST"])
def delete_employee(emp_id: int):
    store.employees = [e for e in store.employees if e["id"] != emp_id]
    flash("Employee removed successfully.", "info")
    return redirect(url_for("employees"))


# ============================================================
# 7. PLANS
# ============================================================
@app.route("/plans")
def plans():
    store.renumber_plans()
    return render_template(
        "plans.html",
        active_page="plans",
        plans=store.plans,
    )


@app.route("/plans/save", methods=["POST"])
def save_plan():
    plan_id = request.form.get("plan_id", "").strip()
    name = request.form.get("name", "").strip()
    vehicle = request.form.get("vehicle", "4-Wheeler")
    mrp = int(request.form.get("mrp", 0))
    discount = int(request.form.get("discount", 0))
    price = max(0, mrp - discount)
    duration = request.form.get("duration", "1 Year")

    if plan_id:
        target_id = int(plan_id)
        for plan in store.plans:
            if plan["id"] == target_id:
                plan["name"] = name
                plan["vehicle"] = vehicle
                plan["mrp"] = mrp
                plan["discount"] = discount
                plan["price"] = price
                plan["duration"] = duration
                flash(f"Plan '{name}' updated successfully!", "success")
                break
    else:
        new_id = max((p["id"] for p in store.plans), default=0) + 1
        new_plan = {
            "id": new_id,
            "sno": len(store.plans) + 1,
            "name": name,
            "vehicle": vehicle,
            "mrp": mrp,
            "discount": discount,
            "price": price,
            "duration": duration,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        store.plans.append(new_plan)
        flash(f"New plan '{name}' created successfully!", "success")

    store.renumber_plans()
    return redirect(url_for("plans"))


@app.route("/plans/delete/<int:plan_id>", methods=["POST"])
def delete_plan(plan_id: int):
    store.plans = [p for p in store.plans if p["id"] != plan_id]
    store.renumber_plans()
    flash("Plan deleted successfully.", "info")
    return redirect(url_for("plans"))


# ============================================================
# 8. PROMO CODES
# ============================================================
@app.route("/promo-codes")
def promo_codes():
    store.renumber_promos()
    return render_template(
        "promo_codes.html",
        active_page="promo_codes",
        promo_codes=store.promo_codes,
    )


@app.route("/promo-codes/save", methods=["POST"])
def save_promo():
    promo_id = request.form.get("promo_id", "").strip()
    code = request.form.get("promo_code", "").strip().upper()
    promo_amount = int(request.form.get("promo_amount", 0))
    min_plan_amount = int(request.form.get("min_plan_amount", 0))
    final_amount = max(0, min_plan_amount - promo_amount)
    usage_limit = int(request.form.get("usage_limit", 100))
    status = request.form.get("status", "Active")
    start_date = request.form.get("start_date", "")
    end_date = request.form.get("end_date", "")

    if promo_id:
        target_id = int(promo_id)
        for promo in store.promo_codes:
            if promo["id"] == target_id:
                promo["promo_code"] = code
                promo["promo_amount"] = promo_amount
                promo["min_plan_amount"] = min_plan_amount
                promo["final_amount"] = final_amount
                promo["usage_limit"] = usage_limit
                promo["status"] = status
                promo["start_date"] = start_date
                promo["end_date"] = end_date
                flash(f"Promo Code '{code}' updated successfully!", "success")
                break
    else:
        new_id = max((p["id"] for p in store.promo_codes), default=0) + 1
        new_promo = {
            "id": new_id,
            "sno": len(store.promo_codes) + 1,
            "promo_code": code,
            "promo_amount": promo_amount,
            "min_plan_amount": min_plan_amount,
            "final_amount": final_amount,
            "usage_limit": usage_limit,
            "used_count": 0,
            "status": status,
            "start_date": start_date,
            "end_date": end_date,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "usages": [],
        }
        store.promo_codes.append(new_promo)
        flash(f"Promo Code '{code}' generated successfully!", "success")

    store.renumber_promos()
    return redirect(url_for("promo_codes"))


@app.route("/promo-codes/delete/<int:promo_id>", methods=["POST"])
def delete_promo(promo_id: int):
    store.promo_codes = [p for p in store.promo_codes if p["id"] != promo_id]
    store.renumber_promos()
    flash("Promo Code deleted successfully.", "info")
    return redirect(url_for("promo_codes"))


# ============================================================
# 9. PAYMENT DETAILS
# ============================================================
@app.route("/payments")
def payments():
    return render_template(
        "payments.html",
        active_page="payments",
        payments=store.payments,
    )


# ============================================================
# 10. PAYMENT SETTINGS
# ============================================================
@app.route("/payment-settings")
def payment_settings():
    return render_template(
        "payment_settings.html",
        active_page="payment_settings",
        settings=store.payment_settings,
    )


@app.route("/payment-settings/update", methods=["POST"])
def update_payment_settings():
    for opt in store.payment_settings:
        opt_id = opt["id"]
        # Checkbox: if checked, will be in form
        is_enabled = bool(request.form.get(f"enabled_{opt_id}"))
        opt["enabled"] = is_enabled

        # Environment Mode
        new_mode = request.form.get(f"mode_{opt_id}")
        if new_mode:
            opt["mode"] = new_mode

        opt["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")

    flash("Payment gateway configurations updated and synchronized successfully!", "success")
    return redirect(url_for("payment_settings"))


# ============================================================
# 11. USER NOTIFICATIONS
# ============================================================
@app.route("/notifications")
def notifications():
    return render_template(
        "notifications.html",
        active_page="notifications",
        notifications=store.notifications,
    )


# ============================================================
# ENTRY POINT
# ============================================================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=True)
