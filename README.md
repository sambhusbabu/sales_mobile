### Sales Mobile

Backend for a React Native (Expo) mobile app that runs on top of **Frappe CRM** and **Frappe HR**.

The app talks only to this app. CRM and HRMS are not modified and none of their methods are overridden. Every call is routed through `sales_mobile.api`, which checks your settings and then calls the existing CRM or HRMS function.

### Features

- **Settings first.** One record, `Sales Mobile Settings`, controls which modules the app shows: Dashboard, Lead, Deal, Contact, Organization, Notes, Tasks, Attendance, Leave, Expense Claim, Employee Advance, Salary Slip, Profile, Notifications.
- **Access control.** Limit the app to a list of roles. System Manager always has access.
- **Branding.** App name, colors, logo, and the login screen headline, subtitle, icon, or image.
- **Navigation.** Choose the tabs and home cards the app renders, in order.
- **Fields.** Limit list columns and detail fields per DocType. Empty means the full CRM or HRMS payload.
- **App update.** Per-platform minimum and latest version, with an optional forced update screen.
- **Push.** Expo push token registration per device, gated by a switch.
- **CRM API.** Lists with the CRM list view, filters, and a search across contact fields. Create, update, delete. Dashboard charts. Full activity timeline. Lead conversion, deal contacts, comments, assignments, attachments.
- **HRMS API.** Attendance, shifts, leave, expense claims, advances, salary slips, notifications, and workflow actions. Same filters and timeline as CRM.
- **Employee profile and user profile** payloads shaped like the HRMS PWA.
- **Guest endpoints** for the pre-login screen: `ping` and `get_login_branding`. Neither requires a session.

### Requirements

- Frappe Framework v16
- [Frappe CRM](https://github.com/frappe/crm)
- [Frappe HR](https://github.com/frappe/hrms) (and its dependency, ERPNext)

### Installation

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app https://github.com/sambhusbabu/sales_mobile --branch version-16
bench --site $SITE install-app sales_mobile
```

CRM and HRMS must already be installed on the site. Then open **Sales Mobile Settings** and turn on the modules you want.

### The mobile app

The Expo client is a separate repository. It needs only:

- `EXPO_PUBLIC_FRAPPE_URL`, the site address
- A login, through Frappe's `/api/method/login`
- The calls listed below

| Purpose | Method |
| --- | --- |
| Site check before saving the address | `sales_mobile.api.ping` |
| Login screen copy | `sales_mobile.api.get_login_branding` |
| App start: user, employee, settings, update rule | `sales_mobile.api.get_bootstrap` |
| Link field search | `sales_mobile.api.search_link` |
| CRM lists, forms, charts, timeline | `sales_mobile.api.crm.*` |
| HRMS lists, forms, charts, timeline, profile | `sales_mobile.api.hrms.*` |

### Contributing

This app uses `pre-commit` for code formatting and linting:

```bash
cd apps/sales_mobile
pre-commit install
```

CI runs pre-commit, Semgrep, and the server tests. To run the tests locally:

```bash
bench --site $SITE set-config allow_tests true
bench --site $SITE run-tests --app sales_mobile
```

### Support

- Issues: https://github.com/sambhusbabu/sales_mobile/issues
- Email: info@sambhusbabu.com

### License

MIT
