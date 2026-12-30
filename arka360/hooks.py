app_name = "arka360"
app_title = "Arka360"
app_publisher = "tranqwality"
app_description = "Arka 360 design integration"
app_email = "info@tranqwality.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "arka360",
# 		"logo": "/assets/arka360/logo.png",
# 		"title": "Arka360",
# 		"route": "/arka360",
# 		"has_permission": "arka360.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/arka360/css/arka360.css"
# app_include_js = "/assets/arka360/js/arka360.js"

# include js, css files in header of web template
# web_include_css = "/assets/arka360/css/arka360.css"
# web_include_js = "/assets/arka360/js/arka360.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "arka360/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {"Opportunity" : "public/js/opportunity.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "arka360/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "arka360.utils.jinja_methods",
# 	"filters": "arka360.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "arka360.install.before_install"
# after_install = "arka360.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "arka360.uninstall.before_uninstall"
# after_uninstall = "arka360.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "arka360.utils.before_app_install"
# after_app_install = "arka360.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "arka360.utils.before_app_uninstall"
# after_app_uninstall = "arka360.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "arka360.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Opportunity": {
		"validate": "arka360.arka360.api.arka360_integration.create_lead_in_arka360",
		"on_update": "arka360.arka360.api.arka360_integration.create_design_for_new_quotes",
	}
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"arka360.tasks.all"
# 	],
# 	"daily": [
# 		"arka360.tasks.daily"
# 	],
# 	"hourly": [
# 		"arka360.tasks.hourly"
# 	],
# 	"weekly": [
# 		"arka360.tasks.weekly"
# 	],
# 	"monthly": [
# 		"arka360.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "arka360.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "arka360.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "arka360.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["arka360.utils.before_request"]
# after_request = ["arka360.utils.after_request"]

# Job Events
# ----------
# before_job = ["arka360.utils.before_job"]
# after_job = ["arka360.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"arka360.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

fixtures = [
     {
        "dt": "Custom Field",
        "filters": [
            [
                "module", "in", ["Arka360"]
            ]
        ]
    },

     {
        "dt": "Property Setter",
        "filters": [
            [
                "module", "in", ["Arka360"]
            ]
        ]
    }
]