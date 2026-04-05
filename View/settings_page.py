from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QMessageBox, QFormLayout,
    QFrame, QTabWidget, QTableWidget, QTableWidgetItem,
    QHeaderView, QDialogButtonBox, QDialog
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont
import qtawesome as qta
from controllers.auth_controller import create_user, get_all_users, delete_user, reset_password, validate_password, can_delete_user
from controllers.service_controller import add_service, get_all_services, update_service, delete_service


class SettingsPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        lbl = QLabel("Settings")
        lbl.setObjectName("sectionTitle")
        lbl.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        layout.addWidget(lbl)

        tabs = QTabWidget()
        layout.addWidget(tabs)

        # Tab 1: User Management (admin only)
        if self.user.role == "admin":
            user_tab = self._build_user_tab()
            tabs.addTab(user_tab, "  User Management")
            tabs.setTabIcon(0, qta.icon('fa5s.users-cog', color='#8CC8F0'))

        # Tab 2: Service Types
        service_tab = self._build_service_tab()
        svc_idx = tabs.count()
        tabs.addTab(service_tab, "  Service Types")
        tabs.setTabIcon(svc_idx, qta.icon('fa5s.tools', color='#8CC8F0'))



    def _build_user_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        self.user_table = QTableWidget()
        self.user_table.setColumnCount(4)
        self.user_table.setHorizontalHeaderLabels(["ID", "Username", "Full Name", "Role"])
        self.user_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.user_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.user_table.setColumnHidden(0, True)
        layout.addWidget(self.user_table)
        self._load_users()

        btn_row = QHBoxLayout()
        add_btn = QPushButton("  Add User")
        add_btn.setIcon(qta.icon('fa5s.user-plus', color='white'))
        add_btn.setIconSize(QSize(13, 13))
        add_btn.setFixedHeight(36)
        add_btn.setObjectName("successBtn")
        add_btn.clicked.connect(self._add_user)
        reset_pwd_btn = QPushButton("  Reset Password")
        reset_pwd_btn.setIcon(qta.icon('fa5s.key', color='white'))
        reset_pwd_btn.setIconSize(QSize(13, 13))
        reset_pwd_btn.setFixedHeight(36)
        reset_pwd_btn.clicked.connect(self._reset_password)
        del_btn = QPushButton("  Delete Selected")
        del_btn.setIcon(qta.icon('fa5s.trash-alt', color='white'))
        del_btn.setIconSize(QSize(13, 13))
        del_btn.setObjectName("dangerBtn")
        del_btn.setFixedHeight(36)
        del_btn.clicked.connect(self._delete_user)
        btn_row.addWidget(add_btn)
        btn_row.addWidget(reset_pwd_btn)
        btn_row.addWidget(del_btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)
        return widget

    def _load_users(self):
        users = get_all_users()
        self.user_table.setRowCount(len(users))
        for row, u in enumerate(users):
            self.user_table.setItem(row, 0, QTableWidgetItem(str(u.id)))
            self.user_table.setItem(row, 1, QTableWidgetItem(u.username))
            self.user_table.setItem(row, 2, QTableWidgetItem(u.full_name))
            self.user_table.setItem(row, 3, QTableWidgetItem(u.role.capitalize()))

    def _add_user(self):
        dlg = AddUserDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            try:
                create_user(data["username"], data["password"],
                            data["full_name"], data["role"])
                self._load_users()
                QMessageBox.information(self, "Success", "User created successfully.")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _delete_user(self):
        row = self.user_table.currentRow()
        if row < 0:
            return
        user_id = int(self.user_table.item(row, 0).text())
        ok, msg = can_delete_user(self.user.id, user_id)
        if not ok:
            QMessageBox.warning(self, "Cannot Delete", msg)
            return
        username = self.user_table.item(row, 1).text()
        reply = QMessageBox.question(
            self, "Confirm", f"Delete user '{username}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            delete_user(user_id)
            self._load_users()

    def _reset_password(self):
        row = self.user_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select", "Please select a user first.")
            return
        user_id = int(self.user_table.item(row, 0).text())
        username = self.user_table.item(row, 1).text()
        dlg = ResetPasswordDialog(username, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            try:
                reset_password(user_id, dlg.get_password())
                QMessageBox.information(self, "Success", f"Password for '{username}' has been reset.")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _build_service_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        self.service_table = QTableWidget()
        self.service_table.setColumnCount(3)
        self.service_table.setHorizontalHeaderLabels(["ID", "Service Name", "Price"])
        self.service_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.service_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.service_table.setColumnHidden(0, True)
        layout.addWidget(self.service_table)
        self._load_services()

        btn_row = QHBoxLayout()
        add_btn = QPushButton("  Add Service Type")
        add_btn.setIcon(qta.icon('fa5s.plus', color='white'))
        add_btn.setIconSize(QSize(13, 13))
        add_btn.setFixedHeight(36)
        add_btn.setObjectName("successBtn")
        add_btn.clicked.connect(self._add_service)
        edit_svc_btn = QPushButton("  Edit Selected")
        edit_svc_btn.setIcon(qta.icon('fa5s.edit', color='white'))
        edit_svc_btn.setIconSize(QSize(13, 13))
        edit_svc_btn.setFixedHeight(36)
        edit_svc_btn.clicked.connect(self._edit_service)
        del_svc_btn = QPushButton("  Delete Selected")
        del_svc_btn.setIcon(qta.icon('fa5s.trash-alt', color='white'))
        del_svc_btn.setIconSize(QSize(13, 13))
        del_svc_btn.setObjectName("dangerBtn")
        del_svc_btn.setFixedHeight(36)
        del_svc_btn.clicked.connect(self._delete_service)
        btn_row.addWidget(add_btn)
        btn_row.addWidget(edit_svc_btn)
        btn_row.addWidget(del_svc_btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)
        return widget

    def _load_services(self):
        services = get_all_services()
        self.service_table.setRowCount(len(services))
        for row, s in enumerate(services):
            self.service_table.setItem(row, 0, QTableWidgetItem(str(s.id)))
            self.service_table.setItem(row, 1, QTableWidgetItem(s.name))
            self.service_table.setItem(row, 2, QTableWidgetItem(f"₱{s.price:,.2f}"))

    def _add_service(self):
        dlg = AddServiceDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            try:
                add_service(data["name"], data["description"],
                            data["price"], data["duration"])
                self._load_services()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _edit_service(self):
        row = self.service_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select", "Please select a service type to edit.")
            return
        service_id = int(self.service_table.item(row, 0).text())
        services = get_all_services()
        service = next((s for s in services if s.id == service_id), None)
        if not service:
            return
        dlg = AddServiceDialog(service=service, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            try:
                update_service(service_id, {
                    "name": data["name"],
                    "description": data["description"],
                    "price": data["price"],
                    "duration_hours": data["duration"],
                })
                self._load_services()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _delete_service(self):
        row = self.service_table.currentRow()
        if row < 0:
            return
        name = self.service_table.item(row, 1).text()
        reply = QMessageBox.question(
            self, "Confirm", f"Delete service type '{name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            service_id = int(self.service_table.item(row, 0).text())
            delete_service(service_id)
            self._load_services()




class ResetPasswordDialog(QDialog):
    def __init__(self, username, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Reset Password — {username}")
        self.setMinimumWidth(340)
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(10)

        self.new_pwd = QLineEdit()
        self.new_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_pwd.setFixedHeight(36)
        self.confirm_pwd = QLineEdit()
        self.confirm_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_pwd.setFixedHeight(36)

        form.addRow("New Password *:", self.new_pwd)
        form.addRow("Confirm *:", self.confirm_pwd)
        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _validate(self):
        ok, msg = validate_password(self.new_pwd.text())
        if not ok:
            QMessageBox.warning(self, "Invalid Password", msg)
            return
        if self.new_pwd.text() != self.confirm_pwd.text():
            QMessageBox.warning(self, "Mismatch", "Passwords do not match.")
            return
        self.accept()

    def get_password(self):
        return self.new_pwd.text()


class AddUserDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New User")
        self.setMinimumWidth(360)
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(10)

        self.username = QLineEdit()
        self.username.setFixedHeight(36)
        self.full_name = QLineEdit()
        self.full_name.setFixedHeight(36)
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setFixedHeight(36)
        self.role = QComboBox()
        self.role.addItems(["cashier", "technician", "admin"])
        self.role.setFixedHeight(36)

        form.addRow("Username *:", self.username)
        form.addRow("Full Name *:", self.full_name)
        form.addRow("Password *:", self.password)
        form.addRow("Role:", self.role)
        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _validate(self):
        if not self.username.text().strip() or not self.password.text() \
                or not self.full_name.text().strip():
            QMessageBox.warning(self, "Required", "All fields are required.")
            return
        if len(self.password.text()) < 6:
            QMessageBox.warning(self, "Password", "Password must be at least 6 characters.")
            return
        self.accept()

    def get_data(self):
        return {
            "username": self.username.text().strip(),
            "full_name": self.full_name.text().strip(),
            "password": self.password.text(),
            "role": self.role.currentText(),
        }


class AddServiceDialog(QDialog):
    def __init__(self, service=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Service Type" if service else "Add Service Type")
        self.setMinimumWidth(360)
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(10)

        self.name = QLineEdit()
        self.name.setFixedHeight(36)
        self.description = QLineEdit()
        self.description.setFixedHeight(36)
        from PyQt6.QtWidgets import QDoubleSpinBox
        self.price = QDoubleSpinBox()
        self.price.setRange(0, 99999)
        self.price.setPrefix("₱ ")
        self.price.setFixedHeight(36)
        self.duration = QDoubleSpinBox()
        self.duration.setRange(0.5, 168)
        self.duration.setValue(1.0)
        self.duration.setSuffix(" hrs")
        self.duration.setFixedHeight(36)

        form.addRow("Service Name *:", self.name)
        form.addRow("Description:", self.description)
        form.addRow("Price:", self.price)
        form.addRow("Duration:", self.duration)
        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        if service:
            self.name.setText(service.name)
            self.description.setText(service.description or "")
            self.price.setValue(service.price)
            self.duration.setValue(service.duration_hours)

    def _validate(self):
        if not self.name.text().strip():
            QMessageBox.warning(self, "Required", "Service name is required.")
            return
        self.accept()

    def get_data(self):
        return {
            "name": self.name.text().strip(),
            "description": self.description.text().strip(),
            "price": self.price.value(),
            "duration": self.duration.value(),
        }
