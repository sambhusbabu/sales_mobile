"""App entry points for the Expo client.

Login stays on Frappe: POST /api/method/login, then call these methods with the
session cookie or an API token. CRM and HRMS methods are imported and called.
Their implementations are not copied and not overridden.
"""

import frappe
from frappe import _
from frappe.utils import now_datetime

from sales_mobile.access import (
	branding_payload,
	fields_payload,
	modules_payload,
	require_access,
	require_doctype,
	require_module,
	tabs_payload,
	update_payload,
)
from sales_mobile.registry import DOCTYPES


@frappe.whitelist(allow_guest=True)  # nosemgrep: guest-whitelisted-method
def ping():
	"""Guest check used by the app before it stores a site address. No login."""
	return {"ok": 1, "app": "sales_mobile"}


@frappe.whitelist()
def has_app_permission() -> bool:
	"""Show the Sales Mobile card on the apps screen only to users allowed to use it."""
	from sales_mobile.access import get_settings

	if frappe.session.user == "Guest":
		return False

	roles = set(frappe.get_roles())
	if "System Manager" in roles or "Administrator" in roles:
		return True

	allowed = {row.role for row in (get_settings().allowed_roles or []) if row.role}
	return not allowed or not roles.isdisjoint(allowed)


@frappe.whitelist(allow_guest=True)  # nosemgrep: guest-whitelisted-method
def get_login_branding():
	"""Login screen copy. No session. Does not call require_access."""
	# Reads the Singles table directly: no session, and no Settings permission needed.
	row = frappe.db.get_singles_dict("Sales Mobile Settings") or {}

	def clean(value):
		text = (value or "").strip()
		return text or None

	return {
		"app_name": clean(row.get("app_name")) or "Sales Mobile",
		"login_text": clean(row.get("login_text")) or "Welcome back",
		"login_subtitle": clean(row.get("login_subtitle")),
		"icon": clean(row.get("login_icon")),
		"image": clean(row.get("login_image")),
	}


@frappe.whitelist()
def get_bootstrap(platform: str | None = None, app_version: str | None = None):
	"""One call for the Expo app start: user, employee, settings, and update rule."""
	settings = require_access()
	from hrms.api import get_current_employee_info, get_current_user_info

	from sales_mobile.api.hrms import hr_settings

	return {
		"user": get_current_user_info(),
		"employee": get_current_employee_info(),
		"hr_settings": hr_settings(),
		"branding": branding_payload(settings),
		"modules": modules_payload(settings),
		"tabs": tabs_payload(settings),
		"fields": fields_payload(settings),
		"update": update_payload(settings, platform, app_version),
		"push": {"enabled": bool(settings.enable_push_notifications)},
	}


@frappe.whitelist(methods=["POST"])
def register_device(expo_push_token: str, platform: str, app_version: str | None = None):
	settings = require_access()
	if not settings.enable_push_notifications:
		frappe.throw(_("Push notifications are turned off in Sales Mobile Settings"))
	if platform not in ("iOS", "Android"):
		frappe.throw(_("Platform must be iOS or Android"))
	if not expo_push_token:
		frappe.throw(_("Expo push token is required"))

	name = frappe.db.get_value("Sales Mobile Device", {"expo_push_token": expo_push_token}, "name")
	values = {
		"user": frappe.session.user,
		"platform": platform,
		"app_version": app_version,
		"last_seen": now_datetime(),
	}
	if name:
		doc = frappe.get_doc("Sales Mobile Device", name)
		doc.check_permission("write")
		doc.update(values)
		doc.save()
		return {"name": doc.name}

	doc = frappe.get_doc({"doctype": "Sales Mobile Device", "expo_push_token": expo_push_token, **values})
	doc.insert()
	return {"name": doc.name}


@frappe.whitelist(methods=["POST"])
def unregister_device(expo_push_token: str):
	require_access()
	name = frappe.db.get_value(
		"Sales Mobile Device",
		{"expo_push_token": expo_push_token, "user": frappe.session.user},
		"name",
	)
	if name:
		frappe.delete_doc("Sales Mobile Device", name)
	return {"ok": True}


@frappe.whitelist()
def search_link(
	doctype: str,
	txt: str = "",
	filters: str | dict | list | None = None,
	page_length: int = 10,
	searchfield: str | None = None,
	reference_doctype: str | None = None,
	start: int = 0,
):
	"""Link-field search. User permissions are never ignored."""
	require_access()
	if doctype in DOCTYPES:
		require_module(DOCTYPES[doctype])
	if reference_doctype in DOCTYPES:
		require_doctype(reference_doctype, DOCTYPES)

	from frappe.desk.search import search_link as _search_link

	return _search_link(
		doctype,
		txt,
		filters=filters,
		page_length=page_length,
		searchfield=searchfield,
		reference_doctype=reference_doctype,
		ignore_user_permissions=False,
		start=start,
	)
