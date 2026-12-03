import streamlit as st
import base64
import json
import pandas as pd
import os
import requests
from datetime import datetime

import sarpong_storage as storage

# -----------------------------------
# 1. APPLICATION SETTINGS
# -----------------------------------

st.set_page_config(
    page_title="Sarpong Sales Management",
    page_icon="\U0001F3E2",
    layout="wide"
)

# -----------------------------------

# -----------------------------------
# 2. TEMPORARY APPLICATION STORAGE
# -----------------------------------

if "customers" not in st.session_state:
    st.session_state.customers = []

if "products" not in st.session_state:
    st.session_state.products = []

if "sales" not in st.session_state:
    st.session_state.sales = []

if "editing_customer" not in st.session_state:
    st.session_state.editing_customer = None

if "edit_product_index" not in st.session_state:
    st.session_state.edit_product_index = None

if "editing_user" not in st.session_state:
    st.session_state.editing_user = None


# -----------------------------------
# 3. UPDATE SALES FROM EDITOR
# -----------------------------------

def update_sales_from_editor():

    edited_data = st.session_state.get("sales_editor")

    if edited_data is None:
        return

    changes = edited_data.get("edited_rows", {})

    for row_index, edited_values in changes.items():

        row_index = int(row_index)

        if row_index >= len(st.session_state.sales):
            continue

        sale = st.session_state.sales[row_index]

        if "Date" in edited_values:
            sale["Date"] = str(edited_values["Date"])

        if "Customer" in edited_values:
            sale["Customer"] = str(edited_values["Customer"])

        if "Phone Number" in edited_values:
            sale["Phone Number"] = str(edited_values["Phone Number"] or "")

        if "Shipping Address" in edited_values:
            sale["Shipping Address"] = str(
                edited_values["Shipping Address"] or ""
            )

        if "Product" in edited_values:
            sale["Product"] = str(edited_values["Product"])

        if "Quantity" in edited_values:
            sale["Quantity"] = int(edited_values["Quantity"])

        if "Unit Price (£)" in edited_values:
            sale["Unit Price"] = float(
                edited_values["Unit Price (£)"]
            )

        sale["Total"] = (
            float(sale["Quantity"]) * float(sale["Unit Price"])
        )

    _sarpong_persist_collections()


# -----------------------------------
# 4. MICROSOFT ENTRA AUTHENTICATION
# -----------------------------------

def get_authenticated_employee():

    try:
        headers = dict(st.context.headers)
    except Exception:
        return None, "Unable to read authentication headers."

    principal_header = next(
        (
            value for key, value in headers.items()
            if key.lower() == "x-ms-client-principal"
        ),
        None
    )

    if not principal_header:
        return None, "Microsoft Entra authentication was not detected."

    try:
        padded_header = principal_header + (
            "=" * (-len(principal_header) % 4)
        )

        decoded = base64.b64decode(
            padded_header,
            validate=True
        )

        principal = json.loads(decoded.decode("utf-8"))

    except Exception:
        return None, "The Microsoft authentication information is invalid."

    claims = principal.get("claims", [])

    if not isinstance(claims, list):
        return None, "Microsoft identity claims could not be verified."

    # Identify the employee using trusted identity claims.
    username = None

    username_claim_types = {
        "preferred_username",
        "upn",
        "email",
        "name",
        "unique_name",
        "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/name",
        "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/emailaddress"
    }

    for claim in claims:

        if not isinstance(claim, dict):
            continue

        claim_type = str(claim.get("typ", "")).lower()
        claim_value = claim.get("val")

        if (
            claim_type in username_claim_types
            and isinstance(claim_value, str)
            and claim_value.strip()
        ):
            username = claim_value.strip()
            break

    if not username:
        username = next(
            (
                value for key, value in headers.items()
                if key.lower() == "x-ms-client-principal-name"
                and isinstance(value, str)
                and value.strip()
            ),
            None
        )

    if not username:
        return None, "The authenticated employee identity is missing."

    # Read only recognised Entra application-role claims.
    role_claim_type = str(
        principal.get("role_typ", "")
    ).lower()

    recognised_role_claims = {
        "roles",
        "role",
        "http://schemas.microsoft.com/ws/2008/06/identity/claims/role"
    }

    if role_claim_type:
        recognised_role_claims.add(role_claim_type)

    assigned_roles = set()

    for claim in claims:

        if not isinstance(claim, dict):
            continue

        claim_type = str(claim.get("typ", "")).lower()
        claim_value = claim.get("val")

        if (
            claim_type in recognised_role_claims
            and isinstance(claim_value, str)
        ):
            assigned_roles.add(claim_value.strip())

    # Fail closed if the employee has no valid application role.
    valid_roles = assigned_roles.intersection({"Admin", "Sales"})

    if len(valid_roles) != 1:
        return None, (
            "Your account must have exactly one valid Sarpong "
            "application role: Admin or Sales. Contact your "
            "Microsoft Entra administrator."
        )

    employee_role = next(iter(valid_roles))

    # Object ID identifies the signed-in Entra account and helps prevent
    # an administrator from accidentally disabling or deleting themselves.
    object_id_claim_types = {
        "oid",
        "http://schemas.microsoft.com/identity/claims/objectidentifier"
    }
    employee_object_id = None
    for claim in claims:
        if not isinstance(claim, dict):
            continue
        if (
            str(claim.get("typ", "")).lower() in object_id_claim_types
            and isinstance(claim.get("val"), str)
            and claim.get("val").strip()
        ):
            employee_object_id = claim.get("val").strip()
            break

    return {
        "username": username,
        "role": employee_role,
        "user_id": employee_object_id
    }, None


# -----------------------------------
# 5. MICROSOFT GRAPH ADMINISTRATION
# -----------------------------------

GRAPH_BASE_URL = "https://graph.microsoft.com/v1.0"
GRAPH_SCOPE = "https://graph.microsoft.com/.default"


@st.cache_resource
def get_managed_identity_credential():
    """Create a reusable credential backed by the App Service managed identity."""
    from azure.identity import ManagedIdentityCredential
    return ManagedIdentityCredential()


def graph_request(method, endpoint, body=None, params=None):
    """Send one authenticated Microsoft Graph request."""
    credential = get_managed_identity_credential()
    access_token = credential.get_token(GRAPH_SCOPE).token
    response = requests.request(
        method=method,
        url=f"{GRAPH_BASE_URL}{endpoint}",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        },
        json=body,
        params=params,
        timeout=30
    )

    if response.status_code >= 400:
        try:
            error_payload = response.json()
        except ValueError:
            error_payload = {}
        graph_error = error_payload.get("error", {}) if isinstance(error_payload, dict) else {}
        error_code = graph_error.get("code", f"HTTP{response.status_code}")
        error_message = graph_error.get("message", response.text[:800])
        raise RuntimeError(f"Microsoft Graph error ({error_code}): {error_message}")

    if response.status_code == 204 or not response.content:
        return {}

    try:
        result = response.json()
    except ValueError:
        result = {"raw_response": response.text[:800]}

    if response.status_code >= 400:
        graph_error = result.get("error", {}) if isinstance(result, dict) else {}
        error_code = graph_error.get("code", "GraphRequestFailed")
        error_message = graph_error.get("message", response.text[:800])
        raise RuntimeError(
            f"Microsoft Graph error ({error_code}): {error_message}"
        )

    return result


def get_sarpong_graph_configuration():
    """Load the Sarpong enterprise app and its Admin/Sales app-role IDs."""
    service_principal_id = os.getenv("SARPONG_APP_SERVICE_PRINCIPAL_ID", "").strip()
    if not service_principal_id:
        raise RuntimeError(
            "The App Service setting SARPONG_APP_SERVICE_PRINCIPAL_ID "
            "has not been configured."
        )

    service_principal = graph_request(
        "GET",
        f"/servicePrincipals/{service_principal_id}",
        params={"$select": "id,displayName,appId,appRoles"}
    )

    roles = {}
    for app_role in service_principal.get("appRoles", []):
        role_value = app_role.get("value")
        if (
            role_value in {"Admin", "Sales"}
            and app_role.get("isEnabled") is True
            and "User" in app_role.get("allowedMemberTypes", [])
        ):
            roles[role_value] = app_role.get("id")

    missing_roles = {"Admin", "Sales"} - set(roles)
    if missing_roles:
        raise RuntimeError(
            "The Sarpong enterprise application is missing an enabled "
            "user app role: " + ", ".join(sorted(missing_roles))
        )

    return service_principal, roles


def get_sarpong_employee_assignments(service_principal_id, roles):
    """List users assigned the Sarpong Admin or Sales app role."""
    assignments = []
    next_url = f"{GRAPH_BASE_URL}/servicePrincipals/{service_principal_id}/appRoleAssignedTo"
    params = {"$top": "999"}

    while next_url:
        if next_url.startswith(GRAPH_BASE_URL):
            endpoint = next_url[len(GRAPH_BASE_URL):]
            page = graph_request("GET", endpoint, params=params)
        else:
            raise RuntimeError("Microsoft Graph returned an unexpected paging URL.")

        for assignment in page.get("value", []):
            if (
                assignment.get("principalType") == "User"
                and assignment.get("appRoleId") in roles.values()
            ):
                assignments.append(assignment)

        next_url = page.get("@odata.nextLink")
        params = None

    employees = []
    for assignment in assignments:
        user = graph_request(
            "GET",
            f"/users/{assignment['principalId']}",
            params={"$select": "id,displayName,userPrincipalName,mail,accountEnabled"}
        )
        role_name = next(
            name for name, role_id in roles.items()
            if role_id == assignment.get("appRoleId")
        )
        employees.append({
            "id": user.get("id"),
            "display_name": user.get("displayName", ""),
            "upn": user.get("userPrincipalName", ""),
            "email": user.get("mail") or user.get("userPrincipalName") or "",
            "enabled": user.get("accountEnabled", False),
            "role": role_name,
            "assignment_id": assignment.get("id")
        })

    return sorted(employees, key=lambda item: item["upn"].lower())


def create_sarpong_employee(display_name, upn, temporary_password):
    """Create a cloud-only Entra user; no licence is assigned by this action."""
    mail_nickname = upn.split("@", 1)[0]
    return graph_request(
        "POST",
        "/users",
        body={
            "accountEnabled": True,
            "displayName": display_name,
            "mailNickname": mail_nickname,
            "userPrincipalName": upn,
            "passwordProfile": {
                "forceChangePasswordNextSignIn": True,
                "password": temporary_password
            }
        }
    )


def assign_sarpong_role(user_id, service_principal_id, role_id):
    """Replace this user's Sarpong role with exactly one selected role."""
    existing = graph_request(
        "GET",
        f"/users/{user_id}/appRoleAssignments",
        params={"$filter": f"resourceId eq {service_principal_id}"}
    )
    for assignment in existing.get("value", []):
        if assignment.get("resourceId", "").lower() == service_principal_id.lower():
            graph_request(
                "DELETE",
                f"/servicePrincipals/{service_principal_id}/appRoleAssignedTo/{assignment['id']}"
            )

    graph_request(
        "POST",
        f"/users/{user_id}/appRoleAssignments",
        body={
            "principalId": user_id,
            "resourceId": service_principal_id,
            "appRoleId": role_id
        }
    )


def remove_sarpong_access(service_principal_id, assignment_id):
    graph_request(
        "DELETE",
        f"/servicePrincipals/{service_principal_id}/appRoleAssignedTo/{assignment_id}"
    )


def update_employee_account(user_id, enabled):
    """Update and verify an employee's Microsoft Entra account status."""
    import time

    desired_enabled = bool(enabled)

    graph_request(
        "PATCH",
        f"/users/{user_id}",
        body={"accountEnabled": desired_enabled}
    )

    updated_user = {}

    for attempt in range(5):
        updated_user = graph_request(
            "GET",
            f"/users/{user_id}",
            params={"$select": "id,displayName,userPrincipalName,accountEnabled"}
        )

        if (
            isinstance(updated_user, dict)
            and updated_user.get("accountEnabled") is desired_enabled
        ):
            return updated_user

        if attempt < 4:
            time.sleep(1)

    actual_enabled = (
        updated_user.get("accountEnabled")
        if isinstance(updated_user, dict)
        else None
    )

    raise RuntimeError(
        f"Microsoft Graph accepted the update but did not confirm "
        f"accountEnabled={desired_enabled} after five checks. "
        f"Last returned value: {actual_enabled!r}"
    )
def delete_employee_account(user_id):
    graph_request("DELETE", f"/users/{user_id}")


current_user, authentication_error = get_authenticated_employee()

if authentication_error:
    st.error(authentication_error)
    st.stop()

user_role = current_user["role"]

# -----------------------------------

# SARPONG SQLITE STARTUP LOAD
if not st.session_state.get("_sarpong_storage_loaded", False):
    try:
        _initial_data = storage.load_all()

        for _name in ("customers", "products", "sales"):
            st.session_state[_name] = _initial_data.get(_name, [])

        st.session_state["_sarpong_storage_loaded"] = True
        st.session_state["_sarpong_storage_snapshot"] = json.dumps(
            {
                name: st.session_state[name]
                for name in ("customers", "products", "sales")
            },
            ensure_ascii=False,
            sort_keys=True,
            default=str
        )

    except Exception as exc:
        st.error(f"Unable to load Sarpong database: {exc}")
        st.stop()

def _sarpong_persist_collections():
    """Save all Sarpong business records immediately and update the snapshot."""
    if not st.session_state.get("_sarpong_storage_loaded", False):
        return False

    collections = ("customers", "products", "sales")
    records = {
        name: st.session_state.get(name, [])
        for name in collections
    }

    snapshot = json.dumps(
        records,
        ensure_ascii=False,
        sort_keys=True,
        default=str
    )

    if snapshot == st.session_state.get("_sarpong_storage_snapshot"):
        return True

    try:
        storage.save_all(
            records["customers"],
            records["products"],
            records["sales"]
        )
        st.session_state["_sarpong_storage_snapshot"] = snapshot
        st.session_state["_sarpong_storage_save_error"] = None
        return True

    except Exception as exc:
        st.session_state["_sarpong_storage_save_error"] = str(exc)
        st.error(f"Sarpong database save failed: {exc}")
        return False


# LIVE SHARED-DATA SYNCHRONISATION
# -----------------------------------

@st.fragment(run_every="3s")
def _sarpong_live_data_sync():
    """Refresh shared records without overwriting unsaved local changes."""
    try:
        collections = ("customers", "products", "sales")

        current_records = {
            name: st.session_state.get(name, [])
            for name in collections
        }

        current_snapshot = json.dumps(
            current_records,
            ensure_ascii=False,
            sort_keys=True,
            default=str
        )

        saved_snapshot = st.session_state.get(
            "_sarpong_storage_snapshot"
        )

        # If this session has unsaved changes, do not replace them.
        if current_snapshot != saved_snapshot:
            return

        latest_data = storage.load_all()

        latest_snapshot = json.dumps(
            latest_data,
            ensure_ascii=False,
            sort_keys=True,
            default=str
        )

        # Another employee has saved new records.
        if latest_snapshot != saved_snapshot:
            for name in collections:
                st.session_state[name] = latest_data.get(name, [])

            st.session_state["_sarpong_storage_snapshot"] = latest_snapshot

            # Refresh Dashboard and the other application sections.
            st.rerun(scope="app")

    except Exception:
        # Retry on the next polling cycle.
        return


_sarpong_live_data_sync()




# -----------------------------------
# 6. APPLICATION HEADING
# -----------------------------------

st.title("Sarpong Ltd")

if user_role == "Admin":

    st.subheader("User Administration")

    st.markdown(
        '<a href="/.auth/logout?post_logout_redirect_uri=%2F" '
        'target="_self">Log Out of Sarpong</a>',
        unsafe_allow_html=True
    )

else:

    st.subheader("Sales Management System")

    st.write(
        "Manage customers, products and sales "
        "in one central application."
    )


st.sidebar.title("Navigation")
st.sidebar.write(f"Logged in as: {current_user['username']}")
st.sidebar.write(f"User role: {user_role}")

st.sidebar.markdown(
    '<a href="/.auth/logout?post_logout_redirect_uri=%2F" '
    'target="_self">Sign out of Microsoft Entra</a>',
    unsafe_allow_html=True
)


# -----------------------------------
# 7. ROLE-BASED NAVIGATION
# -----------------------------------

if user_role == "Admin":

    available_pages = ["User Management"]

else:

    available_pages = [
        "Dashboard",
        "Customers",
        "Products",
        "Record a Sale"
    ]

page = st.sidebar.radio(
    "Select a page",
    available_pages
)


# -----------------------------------
# 8. USER MANAGEMENT (ADMIN ONLY)
# -----------------------------------

if user_role == "Admin" and page == "User Management":

    st.header("Employee Administration")
    st.write(
        "Create employee accounts, assign Sarpong roles, and manage access "
        "to this application. These actions update Microsoft Entra ID."
    )
    st.warning(
        "Changes here affect real Microsoft Entra accounts. Create accounts "
        "only for authorised employees and protect temporary passwords."
    )

    try:
        sarpong_sp, sarpong_roles = get_sarpong_graph_configuration()
        employees = get_sarpong_employee_assignments(
            sarpong_sp["id"], sarpong_roles
        )
    except Exception as error:
        st.error("Microsoft Graph is not ready: " + str(error))
        st.info(
            "The App Service managed identity must be granted the Microsoft "
            "Graph application permissions User.ReadWrite.All, "
            "Application.Read.All, and AppRoleAssignment.ReadWrite.All, "
            "with administrator consent. The app setting "
            "SARPONG_APP_SERVICE_PRINCIPAL_ID must contain the Object ID of "
            "the Sarpong enterprise application."
        )
        st.stop()

    st.caption(f"Connected enterprise application: {sarpong_sp.get('displayName', 'Sarpong')}")

    st.subheader("Current Sarpong employees")
    if employees:
        employee_table = pd.DataFrame([
            {
                "Employee": item["display_name"],
                "Sign-in name": item["upn"],
                "Email": item["email"],
                "Sarpong role": item["role"],
                "Account status": "Enabled" if item["enabled"] else "Disabled"
            }
            for item in employees
        ])
        st.dataframe(employee_table, use_container_width=True, hide_index=True)
    else:
        st.info("No users are currently assigned the Sarpong Admin or Sales role.")

    st.divider()
    st.subheader("Create a new employee account")
    with st.form("create_sarpong_employee_form"):
        new_display_name = st.text_input("Employee full name")
        new_upn = st.text_input(
            "Employee sign-in name (full work account)",
            placeholder="employee@your-verified-domain.com"
        )
        new_password = st.text_input(
            "Temporary password",
            type="password",
            help="Use a strong temporary password and share it securely with the employee."
        )
        new_role = st.selectbox("Sarpong application role", ["Sales", "Admin"])
        create_submitted = st.form_submit_button("Create employee")

    if create_submitted:
        clean_name = new_display_name.strip()
        clean_upn = new_upn.strip().lower()
        if not clean_name or not clean_upn or "@" not in clean_upn or not new_password:
            st.error("Enter the employee's name, a valid sign-in name, and a temporary password.")
        else:
            try:
                created_user = create_sarpong_employee(
                    clean_name, clean_upn, new_password
                )
                try:
                    assign_sarpong_role(
                        created_user["id"], sarpong_sp["id"], sarpong_roles[new_role]
                    )
                    st.success(
                        f"Created {clean_upn} and assigned the {new_role} role. "
                        "The employee must change the temporary password at first sign-in."
                    )
                    st.rerun()
                except Exception as role_error:
                    st.error(
                        f"The Entra account was created, but assigning the {new_role} "
                        f"role failed: {role_error}. Assign the role before the employee signs in."
                    )
            except Exception as error:
                st.error("Could not create the Entra account: " + str(error))

    st.divider()
    st.subheader("Manage an existing employee")
    if employees:
        employee_by_id = {item["id"]: item for item in employees}
        selected_user_id = st.selectbox(
            "Select an employee",
            options=list(employee_by_id),
            format_func=lambda user_id: (
                f"{employee_by_id[user_id]['display_name']} "
                f"({employee_by_id[user_id]['upn']}) — {employee_by_id[user_id]['role']}"
            )
        )
        selected_employee = employee_by_id[selected_user_id]
        is_current_admin = (
            (current_user.get("user_id") and current_user["user_id"].lower() == selected_user_id.lower())
            or current_user["username"].lower() == selected_employee["upn"].lower()
        )

        role_col, status_col = st.columns(2)
        with role_col:
            desired_role = st.selectbox(
                "Change Sarpong role",
                ["Sales", "Admin"],
                index=0 if selected_employee["role"] == "Sales" else 1,
                key="selected_employee_new_role"
            )
            if st.button("Save role change", disabled=is_current_admin):
                try:
                    assign_sarpong_role(
                        selected_user_id, sarpong_sp["id"], sarpong_roles[desired_role]
                    )
                    st.success(f"Updated {selected_employee['upn']} to {desired_role}.")
                    st.rerun()
                except Exception as error:
                    st.error("Could not update the employee role: " + str(error))

        with status_col:
            status_action = "Disable account" if selected_employee["enabled"] else "Enable account"
            if st.button(
                status_action,
                disabled=is_current_admin,
                key=f"toggle_account_{selected_user_id}"
            ):
                try:
                    new_enabled = not selected_employee["enabled"]

                    update_employee_account(
                        selected_user_id,
                        new_enabled
                    )

                    result = "enabled" if new_enabled else "disabled"

                    st.success(
                        f"Successfully {result} {selected_employee['upn']}."
                    )
                    st.rerun()

                except Exception as error:
                    st.error("Could not update the account: " + str(error))

        if is_current_admin:
            st.info("For safety, you cannot change or disable the account you are currently using.")

        st.divider()
        st.subheader("Remove employee or delete account")

        st.write(
            "Choose one action. Both actions use the same confirmation button, "
            "but they have different effects."
        )

        def reset_employee_removal_confirmation():
            st.session_state["confirm_employee_removal_action"] = False

        removal_action = st.radio(
            "Select the action",
            [
                "Remove Sarpong access only",
                "Delete Microsoft Entra account"
            ],
            key="employee_removal_action",
            on_change=reset_employee_removal_confirmation
        )

        if removal_action == "Remove Sarpong access only":
            st.info(
                "This removes the employee's Sarpong application access only. "
                "Their Microsoft Entra account will remain active."
            )
        else:
            st.warning(
                "This permanently removes the employee's Microsoft Entra "
                "account from the active directory and moves it to deleted users. "
                "This affects access to other services using that account too."
            )

        confirm_removal = st.checkbox(
            "I understand and confirm the selected action",
            key="confirm_employee_removal_action"
        )

        if st.button(
            "Confirm selected action",
            key="confirm_selected_employee_removal",
            disabled=is_current_admin or not confirm_removal
        ):
            try:
                if removal_action == "Remove Sarpong access only":
                    remove_sarpong_access(
                        sarpong_sp["id"],
                        selected_employee["assignment_id"]
                    )
                    st.success(
                        "Removed Sarpong access. The Microsoft Entra account remains intact."
                    )
                else:
                    delete_employee_account(selected_user_id)
                    st.success(
                        "The Microsoft Entra account was deleted and moved to deleted users."
                    )

                st.rerun()

            except Exception as error:
                st.error(
                    f"Could not complete the selected action: {str(error)}"
                )

    st.stop()

if user_role == "Sales" and page == "User Management":
    st.error("Access denied.")
    st.stop()


# 8. DASHBOARD PAGE
# -----------------------------------

if page == "Dashboard":

    st.header("Sales Dashboard")

    total_customers = len(st.session_state.customers)
    total_products = len(st.session_state.products)
    total_transactions = len(st.session_state.sales)

    total_revenue = sum(
        float(str(sale["Total"]).replace("£", "").replace(",", "").strip())
        for sale in st.session_state.sales
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Revenue", f"£{total_revenue:,.2f}")
    col2.metric("Transactions", total_transactions)
    col3.metric("Customers", total_customers)
    col4.metric("Products", total_products)

    st.divider()

    st.subheader("Recent Sales")

    if st.session_state.sales:
        recent_sales = pd.DataFrame(st.session_state.sales[::-1])
        st.dataframe(
            recent_sales.head(5),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No sales transactions have been recorded.")

# -----------------------------------
# 9. CUSTOMER MANAGEMENT
# -----------------------------------

elif page == "Customers":

    st.header("Customer Management")

    if "editing_customer" not in st.session_state:
        st.session_state.editing_customer = None

    st.subheader("Add New Customer")

    with st.form("customer_form"):

        customer_name = st.text_input("Customer Name")
        phone_number = st.text_input("Phone Number")
        customer_address = st.text_area(
            "Shipping Address",
            placeholder="House/Building, Street, Town/City, Region, Postcode"
        )
        submitted = st.form_submit_button("Add Customer")

        if submitted:
            if not customer_name.strip():
                st.error("Please enter the customer name.")
            elif not phone_number.strip():
                st.error("Please enter the phone number.")
            elif not customer_address.strip():
                st.error("Please enter the shipping address.")
            else:
                st.session_state.customers.append({
                    "Customer Name": customer_name.strip(),
                    "Phone Number": phone_number.strip(),
                    "Address": customer_address.strip()
                })
                st.success("Customer added successfully!")
                if _sarpong_persist_collections():
                    st.rerun()

    st.divider()

    st.subheader("Customer Records")

    if st.session_state.customers:

        col1, col2, col3, col4, col5 = st.columns([2, 2, 3, 1, 1])
        col1.markdown("**Customer Name**")
        col2.markdown("**Phone Number**")
        col3.markdown("**Shipping Address**")
        col4.markdown("**Edit**")
        col5.markdown("**Delete**")

        st.divider()

        for i, customer in enumerate(st.session_state.customers):

            col1, col2, col3, col4, col5 = st.columns([2, 2, 3, 1, 1])

            col1.write(customer["Customer Name"])
            col2.write(customer["Phone Number"])
            col3.write(customer.get("Address") or "—")

            if col4.button("Edit", key=f"edit_{i}"):
                st.session_state.editing_customer = i
                st.rerun()

            if col5.button("Delete", key=f"delete_{i}"):
                st.session_state.customers.pop(i)
                st.session_state.editing_customer = None
                st.success("Customer deleted successfully!")
                if _sarpong_persist_collections():
                    st.rerun()

        if st.session_state.editing_customer is not None:

            edit_index = st.session_state.editing_customer

            if edit_index < len(st.session_state.customers):

                customer = st.session_state.customers[edit_index]

                st.divider()
                st.subheader("Edit Customer Details")

                with st.form("edit_customer_form"):

                    updated_name = st.text_input(
                        "Customer Name",
                        value=customer["Customer Name"]
                    )
                    updated_phone = st.text_input(
                        "Phone Number",
                        value=customer["Phone Number"]
                    )
                    updated_address = st.text_area(
                        "Shipping Address",
                        value=customer.get("Address", "")
                    )

                    save_changes = st.form_submit_button("Update Customer")

                    if save_changes:
                        if not updated_name.strip():
                            st.error("Please enter the customer name.")
                        elif not updated_phone.strip():
                            st.error("Please enter the phone number.")
                        elif not updated_address.strip():
                            st.error("Please enter the shipping address.")
                        else:
                            st.session_state.customers[edit_index] = {
                                "Customer Name": updated_name.strip(),
                                "Phone Number": updated_phone.strip(),
                                "Address": updated_address.strip()
                            }
                            st.session_state.editing_customer = None
                            st.success("Customer details updated successfully!")
                            if _sarpong_persist_collections():
                                st.rerun()

                if st.button("Cancel Editing"):
                    st.session_state.editing_customer = None
                    st.rerun()

    else:
        st.info("No customers have been added yet.")

# -----------------------------------
# 10. PRODUCT MANAGEMENT
# -----------------------------------

elif page == "Products":

    st.header("Product Management")

    if "edit_product_index" not in st.session_state:
        st.session_state.edit_product_index = None

    st.subheader("Add New Product")

    with st.form("product_form"):

        product_name = st.text_input("Product Name")

        price = st.number_input(
            "Product Price (£)",
            min_value=0.01,
            value=1.00,
            step=0.50
        )

        submitted = st.form_submit_button("Add Product")

        if submitted:
            if not product_name.strip():
                st.error("Please enter the product name.")
            elif price <= 0:
                st.error("Please enter a valid product price.")
            else:
                st.session_state.products.append({
                    "Product Name": product_name.strip(),
                    "Price": float(price)
                })
                st.success("Product added successfully!")
                if _sarpong_persist_collections():
                    st.rerun()

    st.divider()

    if st.session_state.products:

        st.subheader("Manage Products")

        for index, product in enumerate(st.session_state.products):

            col1, col2, col3, col4 = st.columns([3, 2, 1, 1])

            with col1:
                st.write(product["Product Name"])

            with col2:
                st.write(f"£{float(product['Price']):,.2f}")

            with col3:
                if st.button("Edit", key=f"edit_product_{index}"):
                    st.session_state.edit_product_index = index
                    st.session_state.edit_product_name = product["Product Name"]
                    st.session_state.edit_product_price = float(product["Price"])
                    st.rerun()

            with col4:
                if st.button("Delete", key=f"delete_product_{index}"):
                    st.session_state.products.pop(index)
                    st.session_state.edit_product_index = None
                    st.success("Product deleted successfully!")
                    if _sarpong_persist_collections():
                        st.rerun()

        if st.session_state.edit_product_index is not None:

            edit_index = st.session_state.edit_product_index

            st.divider()
            st.subheader("Edit Product Details")

            with st.form("edit_product_form"):

                updated_name = st.text_input(
                    "Product Name",
                    value=st.session_state.edit_product_name
                )

                updated_price = st.number_input(
                    "Product Price (£)",
                    min_value=0.01,
                    value=st.session_state.edit_product_price,
                    step=0.50
                )

                save_changes = st.form_submit_button("Save Changes")

                if save_changes:
                    if not updated_name.strip():
                        st.error("Please enter the product name.")
                    elif updated_price <= 0:
                        st.error("Please enter a valid product price.")
                    else:
                        st.session_state.products[edit_index] = {
                            "Product Name": updated_name.strip(),
                            "Price": float(updated_price)
                        }
                        st.session_state.edit_product_index = None
                        st.success("Product updated successfully!")
                        if _sarpong_persist_collections():
                            st.rerun()

            if st.button("Cancel Editing", key="cancel_product_edit"):
                st.session_state.edit_product_index = None
                st.rerun()

    else:
        st.info("No products have been added yet.")

# -----------------------------------
# 11. RECORD SALES
# -----------------------------------

elif page == "Record a Sale":

    st.header("Record a Sale")

    st.subheader("New Sale")

    if not st.session_state.customers:
        st.warning("Please add a customer before recording a sale.")

    elif not st.session_state.products:
        st.warning("Please add a product before recording a sale.")

    else:

        customer_names = [
            c["Customer Name"] for c in st.session_state.customers
        ]
        product_names = [
            p["Product Name"] for p in st.session_state.products
        ]

        # The customer selector sits outside the form so the shipping
        # address updates immediately when a different customer is chosen.
        selected_customer = st.selectbox(
            "Select Customer",
            customer_names,
            key="sale_customer_select"
        )

        selected_customer_details = next(
            c for c in st.session_state.customers
            if c["Customer Name"] == selected_customer
        )
        selected_address = selected_customer_details.get("Address", "")
        selected_phone = selected_customer_details.get("Phone Number", "")

        st.text_input(
            "Phone Number (from customer record)",
            value=selected_phone,
            disabled=True,
            key=f"sale_phone_display_{selected_customer}"
        )

        if selected_address:
            st.text_area(
                "Shipping Address (from customer record)",
                value=selected_address,
                disabled=True,
                key=f"sale_address_display_{selected_customer}"
            )
        else:
            st.warning(
                "This customer has no shipping address. "
                "Add one under Customers."
            )

        with st.form("record_sale_form"):

            selected_product = st.selectbox("Select Product", product_names)

            quantity = st.number_input(
                "Quantity",
                min_value=1,
                value=1,
                step=1
            )

            submitted = st.form_submit_button("Record Sale")

            if submitted:

                selected_product_details = next(
                    p for p in st.session_state.products
                    if p["Product Name"] == selected_product
                )

                unit_price = float(selected_product_details["Price"])
                total = quantity * unit_price

                sale_record = {
                    "Transaction Number": len(st.session_state.sales) + 1,
                    "Date": datetime.now().strftime("%d/%m/%Y %H:%M"),
                    "Customer": selected_customer,
                    "Phone Number": selected_phone,
                    "Shipping Address": selected_address,
                    "Product": selected_product,
                    "Quantity": int(quantity),
                    "Unit Price": unit_price,
                    "Total": total
                }

                st.session_state.sales.append(sale_record)

                if "sales_editor" in st.session_state:
                    del st.session_state["sales_editor"]

                st.success("Sale recorded successfully!")
                if _sarpong_persist_collections():
                    st.rerun()

    st.divider()

    st.subheader("Sales Records")

    if st.session_state.sales:

        sales_data = []

        for sale in st.session_state.sales:
            sales_data.append({
                "Transaction Number": sale["Transaction Number"],
                "Date": sale["Date"],
                "Customer": sale["Customer"],
                "Phone Number": sale.get("Phone Number", ""),
                "Shipping Address": sale.get("Shipping Address", ""),
                "Product": sale["Product"],
                "Quantity": sale["Quantity"],
                "Unit Price (£)": float(sale["Unit Price"]),
                "Total (£)": float(sale["Total"])
            })

        sales_df = pd.DataFrame(sales_data)

        st.info(
            "To edit a sale, click directly into a cell and change its value. "
            "Your changes are saved automatically."
        )

        st.data_editor(
            sales_df,
            key="sales_editor",
            on_change=update_sales_from_editor,
            use_container_width=True,
            hide_index=True,
            disabled=["Transaction Number", "Total (£)"],
            column_config={
                "Transaction Number": st.column_config.NumberColumn(
                    "Transaction Number"
                ),
                "Date": st.column_config.TextColumn(
                    "Date (DD/MM/YYYY HH:MM)"
                ),
                "Customer": st.column_config.TextColumn("Customer"),
                "Phone Number": st.column_config.TextColumn("Phone Number"),
                "Shipping Address": st.column_config.TextColumn(
                    "Shipping Address"
                ),
                "Product": st.column_config.TextColumn("Product"),
                "Quantity": st.column_config.NumberColumn(
                    "Quantity", min_value=1, step=1
                ),
                "Unit Price (£)": st.column_config.NumberColumn(
                    "Unit Price (£)", min_value=0, format="£%.2f"
                ),
                "Total (£)": st.column_config.NumberColumn(
                    "Total (£)", format="£%.2f"
                )
            }
        )

        st.subheader("Delete a Sales Record")

        transaction_numbers = [
            sale["Transaction Number"] for sale in st.session_state.sales
        ]

        selected_transaction = st.selectbox(
            "Select Transaction Number to Delete",
            transaction_numbers,
            key="delete_sale_selection"
        )

        if st.button("Delete Selected Sale", type="primary"):

            st.session_state.sales = [
                sale for sale in st.session_state.sales
                if sale["Transaction Number"] != selected_transaction
            ]

            if "sales_editor" in st.session_state:
                del st.session_state["sales_editor"]

            st.success("Sales record deleted successfully!")
            if _sarpong_persist_collections():
                st.rerun()

        st.divider()

        st.subheader("Sales Summary")

        total_revenue = sum(
            float(sale["Total"]) for sale in st.session_state.sales
        )
        total_transactions = len(st.session_state.sales)

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Total Revenue", f"£{total_revenue:,.2f}")

        with col2:
            st.metric("Total Transactions", total_transactions)

    else:
        st.info("No sales records available yet.")


# Final safety save for any changes made during this run.
_sarpong_persist_collections()