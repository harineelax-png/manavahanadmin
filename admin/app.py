"""MANA Vahanamitra Admin Panel
Built with Flask, Responsive Layout, Dark/Light Mode, Animated Collapsible Navigation.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta
from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from data.mock_data import store

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "mana-vahanamitra-admin-secure-key-2026")


def _field(name, label, value="", field_type="text", required=True, options=None, placeholder="", readonly=False, minimum=None):
    return {
        "name": name,
        "label": label,
        "value": value,
        "type": field_type,
        "required": required,
        "options": options or [],
        "placeholder": placeholder,
        "readonly": readonly,
        "min": minimum,
    }


def _render_form_screen(title, subtitle, list_endpoint, post_endpoint, fields, submit_label, hidden_fields=None, calculated_fields=None):
    return render_template(
        "form_screen.html",
        screen_title=title,
        screen_subtitle=subtitle,
        list_endpoint=list_endpoint,
        post_endpoint=post_endpoint,
        fields=fields,
        submit_label=submit_label,
        hidden_fields=hidden_fields or [],
        calculated_fields=calculated_fields,
    )


def _record_by_id(records, record_id):
    record = next((item for item in records if item["id"] == record_id), None)
    if record is None:
        abort(404)
    return record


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

    user_id = request.args.get("vehicles", type=int)
    if user_id is not None:
        user = _record_by_id(store.users, user_id)
        vehicles = store.get_user_vehicles(user_id)
        return render_template(
            "detail_screen.html",
            screen_title=f"{user['name']}'s Registered Vehicles",
            screen_subtitle=f"{len(vehicles)} vehicle(s) registered to this user",
            list_endpoint="users",
            detail_sections=[
                {
                    "title": vehicle["reg_number"],
                    "fields": [
                        ("Vehicle Type", vehicle["type"]),
                        ("Model", vehicle["model"]),
                        ("Fuel Type", vehicle["fuel_type"]),
                        ("Insurance", vehicle["insurance"]["status"]),
                        ("PUC", vehicle["puc"]["status"]),
                        ("QR Shield Code", vehicle["qr_code"]),
                        ("RTO", vehicle["rto"]),
                    ],
                }
                for vehicle in vehicles
            ]
            or [{"title": "Vehicles", "fields": [("Status", "No vehicles found for this user.")]}],
        )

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
    vehicle_id = request.args.get("detail", type=int)
    if vehicle_id is not None:
        vehicle = _record_by_id(store.vehicles, vehicle_id)
        user = next((item for item in store.users if item["id"] == vehicle["user_id"]), {})
        contacts = user.get("emergency_contacts", {})
        return render_template(
            "detail_screen.html",
            screen_title=f"Vehicle Details: {vehicle['reg_number']}",
            screen_subtitle="Vehicle specifications, compliance, and owner emergency contacts",
            list_endpoint="vehicles",
            detail_sections=[
                {
                    "title": "Vehicle Specifications & Compliance",
                    "fields": [
                        ("Registration", vehicle["reg_number"]),
                        ("Vehicle Type", vehicle["type"]),
                        ("Make & Model", vehicle["model"]),
                        ("Color", vehicle["color"]),
                        ("Fuel Type", vehicle["fuel_type"]),
                        ("RTO Authority", vehicle["rto"]),
                        ("Chassis Number", vehicle["chassis_no"]),
                        ("Engine Number", vehicle["engine_no"]),
                        ("QR Shield Code", vehicle["qr_code"]),
                        ("Insurance Policy", vehicle["insurance"]["provider"]),
                        ("Insurance Expiry", vehicle["insurance"]["expiry"]),
                        ("PUC Certificate", vehicle["puc"]["cert_no"]),
                        ("PUC Status", vehicle["puc"]["status"]),
                    ],
                },
                {
                    "title": "Owner & Emergency Contacts",
                    "fields": [
                        ("Owner", vehicle["owner"]),
                        ("Owner Phone", vehicle["user_phone"]),
                        ("Blood Group", user.get("blood_group", "N/A")),
                        ("Emergency Contact", contacts.get("contact_name", "N/A")),
                        ("Relationship", contacts.get("relation", "N/A")),
                        ("Primary Contact 1", contacts.get("primary_1", "N/A")),
                        ("Primary Contact 2", contacts.get("primary_2", "N/A")),
                        ("Primary Contact 3", contacts.get("primary_3", "N/A")),
                    ],
                },
            ],
        )

    return render_template(
        "vehicles.html",
        active_page="vehicles",
        vehicles=store.vehicles,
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
    form_mode = request.args.get("form")
    if form_mode in {"create", "edit"}:
        ad = _record_by_id(store.ads, request.args.get("id", type=int)) if form_mode == "edit" else {}
        return _render_form_screen(
            "Edit Advertisement" if ad else "Create New Advertisement",
            "Configure the campaign, placement, media asset, and status.",
            "ads",
            "save_ad",
            [
                _field("title", "Ad Title / Campaign Name", ad.get("title", ""), placeholder="e.g. Monsoon QR Safety Drive"),
                _field("media_type", "Media Type", ad.get("media_type", "Image"), "select", options=[("Image", "Image Banner"), ("Video", "Video Ad (MP4 / Short)")]),
                _field("placement", "Placement Slot", ad.get("placement", "Home Banner Top"), "select", options=[("Home Banner Top", "Home Banner Top"), ("Onboarding Carousel", "Onboarding Carousel"), ("Plans Page Banner", "Plans Page Banner"), ("Vehicle Details Footer", "Vehicle Details Footer")]),
                _field("media_url", "Media Asset", ad.get("media_url", "/static/media/ad_monsoon.svg"), "select", options=[("/static/media/ad_monsoon.svg", "Monsoon Campaign Banner"), ("/static/media/ad_qr_video.svg", "Smart QR Shield (Video)"), ("/static/media/ad_ev_offer.svg", "EV Owner Shield Banner"), ("/static/media/ad_sos_video.svg", "Emergency SOS Demo (Video)"), ("/static/media/ad_insurance.svg", "Instant Insurance Renewal")]),
                _field("status", "Status", ad.get("status", "Active"), "select", options=[("Active", "Active"), ("Paused", "Paused")]),
            ],
            "Save Advertisement",
            [("ad_id", ad["id"])] if ad else [],
        )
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
    form_mode = request.args.get("form")
    if form_mode in {"create", "edit"}:
        employee = _record_by_id(store.employees, request.args.get("id", type=int)) if form_mode == "edit" else {}
        return _render_form_screen(
            "Edit Employee" if employee else "Add New Employee",
            "Manage staff directory and access credentials.",
            "employees",
            "save_employee",
            [
                _field("emp_code", "Employee Code", employee.get("emp_code", ""), placeholder="e.g. MV-EMP-006"),
                _field("name", "Full Name", employee.get("name", ""), placeholder="e.g. Rahul Sharma"),
                _field("number", "Phone Number", employee.get("number", ""), placeholder="+91 98000 00000"),
                _field("mail", "Email Address", employee.get("mail", ""), "email", placeholder="name@vahanamitra.in"),
                _field("password", "Access Password", employee.get("password", ""), placeholder="Secure Password"),
                _field("role", "Role / Designation", employee.get("role", "Support Executive"), "select", options=[("Operations Lead", "Operations Lead"), ("Support Executive", "Support Executive"), ("Fleet Onboarding", "Fleet Onboarding"), ("Finance & Billing", "Finance & Billing"), ("QR Dispatch Manager", "QR Dispatch Manager")]),
            ],
            "Save Employee",
            [("emp_id", employee["id"])] if employee else [],
        )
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
    form_mode = request.args.get("form")
    if form_mode in {"create", "edit"}:
        plan = _record_by_id(store.plans, request.args.get("id", type=int)) if form_mode == "edit" else {}
        return _render_form_screen(
            "Edit Subscription Plan" if plan else "Create Subscription Plan",
            "Configure vehicle eligibility, pricing, discount, and duration.",
            "plans",
            "save_plan",
            [
                _field("name", "Plan Name", plan.get("name", ""), placeholder="e.g. 4W Smart Shield"),
                _field("vehicle", "Vehicle Type", plan.get("vehicle", "4-Wheeler"), "select", options=[("2-Wheeler", "2-Wheeler"), ("4-Wheeler", "4-Wheeler"), ("EV (2W & 4W)", "EV (2W & 4W)"), ("Commercial", "Commercial")]),
                _field("mrp", "MRP (₹)", plan.get("mrp", 999), "number", minimum=0),
                _field("discount", "Discount (₹)", plan.get("discount", 200), "number", minimum=0),
                _field("price", "Final Selling Price (₹)", plan.get("price", 799), "number", required=False, readonly=True),
                _field("duration", "Plan Duration", plan.get("duration", "1 Year"), "select", options=[("1 Year", "1 Year"), ("2 Years", "2 Years"), ("3 Years", "3 Years"), ("Lifetime Shield", "Lifetime Shield")]),
            ],
            "Save Plan",
            [("plan_id", plan["id"])] if plan else [],
            ["mrp", "discount", "price"],
        )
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
    form_mode = request.args.get("form")
    if form_mode in {"create", "edit"}:
        promo = _record_by_id(store.promo_codes, request.args.get("id", type=int)) if form_mode == "edit" else {}
        return _render_form_screen(
            "Edit Promo Code" if promo else "Create Promo Code",
            "Set discount rules, redemption limits, and validity dates.",
            "promo_codes",
            "save_promo",
            [
                _field("promo_code", "Promo Code", promo.get("promo_code", ""), placeholder="e.g. MONSOON200"),
                _field("promo_amount", "Promo Discount (₹)", promo.get("promo_amount", 100), "number", minimum=0),
                _field("min_plan_amount", "Minimum Plan Amount (₹)", promo.get("min_plan_amount", 399), "number", minimum=0),
                _field("final_amount", "Final Amount (₹)", promo.get("final_amount", 299), "number", required=False, readonly=True),
                _field("usage_limit", "Usage Limit", promo.get("usage_limit", 500), "number", minimum=0),
                _field("status", "Status", promo.get("status", "Active"), "select", options=[("Active", "Active"), ("Inactive", "Inactive"), ("Expired", "Expired")]),
                _field("start_date", "Start Date", promo.get("start_date", datetime.now().strftime("%Y-%m-%d")), "date"),
                _field("end_date", "End Date", promo.get("end_date", (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")), "date"),
            ],
            "Save Promo Code",
            [("promo_id", promo["id"])] if promo else [],
            ["min_plan_amount", "promo_amount", "final_amount"],
        )
    return render_template(
        "promo_codes.html",
        active_page="promo_codes",
        promo_codes=store.promo_codes,
    )


@app.route("/promo-codes/<int:promo_id>/usage")
def promo_usage(promo_id: int):
    promo = _record_by_id(store.promo_codes, promo_id)
    return render_template(
        "detail_screen.html",
        screen_title=f"Usage History: {promo['promo_code']}",
        screen_subtitle=f"{promo['used_count']} redemption(s) recorded",
        list_endpoint="promo_codes",
        detail_sections=[
            {
                "title": "Promo Code",
                "fields": [
                    ("Code", promo["promo_code"]),
                    ("Status", promo["status"]),
                    ("Usage Limit", promo["usage_limit"]),
                    ("Used Count", promo["used_count"]),
                ],
            }
        ],
        usage_rows=promo.get("usages", []),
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
    notification_sno = request.args.get("detail", type=int)
    if notification_sno is not None:
        notification = next((item for item in store.notifications if item["sno"] == notification_sno), None)
        if notification is None:
            abort(404)
        return render_template(
            "detail_screen.html",
            screen_title=f"Incident: {notification['title']}",
            screen_subtitle="Full SOS incident details and dispatched emergency contacts",
            list_endpoint="notifications",
            detail_sections=[
                {
                    "title": "Sender & Incident",
                    "fields": [
                        ("Sender", notification["sender_name"]),
                        ("Sender Phone", notification["sender_phone"]),
                        ("Location / Note", notification["contact_info"]),
                        ("Sent At", notification["sent_at"]),
                        ("Sender Image", notification["sender_image"]),
                    ],
                },
                {
                    "title": "Target Vehicle & Owner",
                    "fields": [
                        ("Registration", notification["reg_number"]),
                        ("Owner", notification["owner"]),
                        ("QR Code", notification["qr_code"]),
                    ],
                },
                {
                    "title": "Emergency Contacts",
                    "fields": [
                        ("Contact Name", notification["contact_name"]),
                        ("Relationship", notification["relation"]),
                        ("Primary 1", notification["primary_1"]),
                        ("Primary 2", notification["primary_2"]),
                        ("Primary 3", notification["primary_3"]),
                    ],
                },
            ],
        )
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
