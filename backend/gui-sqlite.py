import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox


class SQLiteManager:
    def __init__(self, root):
        self.root = root
        self.root.title("SQLite Manager")
        self.root.geometry("1200x700")

        self.conn = None
        self.current_db = None
        self.current_table = None

        self.create_ui()
        self.load_databases()

    # =========================
    # UI
    # =========================

    def create_ui(self):
        # Top bar
        top_bar = ttk.Frame(self.root)
        top_bar.pack(fill="x", padx=10, pady=10)

        ttk.Label(
            top_bar,
            text="SQLite Manager",
            font=("Arial", 16, "bold")
        ).pack(side="left")

        self.db_label = ttk.Label(
            top_bar,
            text="No database selected"
        )
        self.db_label.pack(side="left", padx=20)

        ttk.Button(
            top_bar,
            text="Reload Databases",
            command=self.load_databases
        ).pack(side="right")

        # Main
        main = ttk.PanedWindow(
            self.root,
            orient="horizontal"
        )
        main.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        # =========================
        # Left panel
        # =========================

        left = ttk.Frame(main)
        main.add(left, weight=1)

        # Databases
        ttk.Label(
            left,
            text="Databases",
            font=("Arial", 11, "bold")
        ).pack(anchor="w")

        self.db_list = tk.Listbox(
            left,
            height=8
        )
        self.db_list.pack(
            fill="x",
            pady=(5, 15)
        )

        self.db_list.bind(
            "<<ListboxSelect>>",
            self.on_database_select
        )

        # Tables
        ttk.Label(
            left,
            text="Tables",
            font=("Arial", 11, "bold")
        ).pack(anchor="w")

        self.table_list = tk.Listbox(left)
        self.table_list.pack(
            fill="both",
            expand=True,
            pady=5
        )

        self.table_list.bind(
            "<<ListboxSelect>>",
            self.on_table_select
        )

        # =========================
        # Right panel
        # =========================

        right = ttk.Frame(main)
        main.add(right, weight=5)

        # Toolbar
        toolbar = ttk.Frame(right)
        toolbar.pack(
            fill="x",
            pady=(0, 10)
        )

        ttk.Button(
            toolbar,
            text="Add",
            command=self.add_row
        ).pack(side="left", padx=2)

        ttk.Button(
            toolbar,
            text="Edit",
            command=self.edit_row
        ).pack(side="left", padx=2)

        ttk.Button(
            toolbar,
            text="Delete",
            command=self.delete_row
        ).pack(side="left", padx=2)

        ttk.Button(
            toolbar,
            text="Refresh",
            command=self.refresh_table
        ).pack(side="left", padx=2)

        self.table_label = ttk.Label(
            toolbar,
            text=""
        )
        self.table_label.pack(
            side="right"
        )

        # Table container
        table_frame = ttk.Frame(right)
        table_frame.pack(
            fill="both",
            expand=True
        )

        self.tree = ttk.Treeview(
            table_frame,
            show="headings",
            selectmode="browse"
        )

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.tree.xview
        )

        self.tree.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        self.tree.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        vertical_scroll.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        horizontal_scroll.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        table_frame.rowconfigure(
            0,
            weight=1
        )

        table_frame.columnconfigure(
            0,
            weight=1
        )

        self.tree.bind(
            "<Double-1>",
            lambda event: self.edit_row()
        )

        # Status bar
        self.status_label = ttk.Label(
            self.root,
            text="Ready",
            anchor="w"
        )

        self.status_label.pack(
            fill="x",
            padx=10,
            pady=(0, 5)
        )

    # =========================
    # Database
    # =========================

    def load_databases(self):
        self.db_list.delete(
            0,
            tk.END
        )

        extensions = (
            ".db",
            ".sqlite",
            ".sqlite3"
        )

        current_folder = os.getcwd()

        databases = [
            file
            for file in os.listdir(current_folder)
            if file.lower().endswith(extensions)
        ]

        databases.sort()

        for database in databases:
            self.db_list.insert(
                tk.END,
                database
            )

        self.status_label.config(
            text=f"Found {len(databases)} database(s)"
        )

        # Auto-open if only one DB
        if len(databases) == 1:
            self.db_list.selection_set(0)

            db_path = os.path.join(
                current_folder,
                databases[0]
            )

            self.open_database(db_path)

    def on_database_select(self, event):
        selection = self.db_list.curselection()

        if not selection:
            return

        db_name = self.db_list.get(
            selection[0]
        )

        db_path = os.path.join(
            os.getcwd(),
            db_name
        )

        self.open_database(db_path)

    def open_database(self, path):
        try:
            if self.conn:
                self.conn.close()

            self.conn = sqlite3.connect(path)

            self.current_db = path
            self.current_table = None

            self.db_label.config(
                text=os.path.basename(path)
            )

            self.clear_tree()

            self.load_tables()

        except Exception as e:
            messagebox.showerror(
                "Database Error",
                str(e)
            )

    # =========================
    # Tables
    # =========================

    def load_tables(self):
        self.table_list.delete(
            0,
            tk.END
        )

        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)

        tables = cursor.fetchall()

        for row in tables:
            self.table_list.insert(
                tk.END,
                row[0]
            )

        self.status_label.config(
            text=f"{len(tables)} table(s)"
        )

    def on_table_select(self, event):
        selection = self.table_list.curselection()

        if not selection:
            return

        self.current_table = self.table_list.get(
            selection[0]
        )

        self.load_table_data()

    def load_table_data(self):
        if not self.conn or not self.current_table:
            return

        try:
            self.clear_tree()

            cursor = self.conn.cursor()

            # Columns
            cursor.execute(
                f'PRAGMA table_info("{self.current_table}")'
            )

            table_info = cursor.fetchall()

            columns = [
                row[1]
                for row in table_info
            ]

            self.tree["columns"] = columns

            for column in columns:
                self.tree.heading(
                    column,
                    text=column
                )

                self.tree.column(
                    column,
                    width=150,
                    minwidth=80,
                    anchor="w"
                )

            # Rows
            cursor.execute(
                f'SELECT * FROM "{self.current_table}" LIMIT 1000'
            )

            rows = cursor.fetchall()

            for row in rows:
                display_values = [
                    "NULL" if value is None else value
                    for value in row
                ]

                self.tree.insert(
                    "",
                    tk.END,
                    values=display_values
                )

            self.table_label.config(
                text=self.current_table
            )

            self.status_label.config(
                text=f"{len(rows)} row(s)"
            )

        except Exception as e:
            messagebox.showerror(
                "Error",
                str(e)
            )

    # =========================
    # CRUD
    # =========================

    def add_row(self):
        if not self.current_table:
            messagebox.showwarning(
                "Warning",
                "Please select a table first."
            )
            return

        table_info = self.get_table_info()

        window = tk.Toplevel(self.root)
        window.title(
            f"Add - {self.current_table}"
        )
        window.geometry("500x500")

        container = ttk.Frame(window)
        container.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        entries = {}

        row_index = 0

        for column in table_info:
            name = column[1]
            data_type = column[2]
            primary_key = column[5]

            # INTEGER PRIMARY KEY usually auto increment
            if primary_key and data_type.upper() == "INTEGER":
                continue

            ttk.Label(
                container,
                text=f"{name} ({data_type})"
            ).grid(
                row=row_index,
                column=0,
                sticky="w",
                pady=5
            )

            entry = ttk.Entry(
                container,
                width=40
            )

            entry.grid(
                row=row_index,
                column=1,
                sticky="ew",
                pady=5,
                padx=(10, 0)
            )

            entries[name] = entry

            row_index += 1

        container.columnconfigure(
            1,
            weight=1
        )

        def save():
            try:
                columns = []
                values = []

                for column, entry in entries.items():
                    value = entry.get()

                    # Empty input -> NULL
                    if value == "":
                        value = None

                    columns.append(column)
                    values.append(value)

                quoted_columns = ", ".join(
                    f'"{column}"'
                    for column in columns
                )

                placeholders = ", ".join(
                    "?"
                    for _ in columns
                )

                sql = f"""
                    INSERT INTO "{self.current_table}"
                    ({quoted_columns})
                    VALUES ({placeholders})
                """

                self.conn.execute(
                    sql,
                    values
                )

                self.conn.commit()

                window.destroy()

                self.load_table_data()

            except Exception as e:
                messagebox.showerror(
                    "Insert Error",
                    str(e)
                )

        ttk.Button(
            container,
            text="Save",
            command=save
        ).grid(
            row=row_index,
            column=0,
            columnspan=2,
            pady=20
        )

    def edit_row(self):
        if not self.current_table:
            return

        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a row."
            )
            return

        primary_key = self.get_primary_key()

        if not primary_key:
            messagebox.showerror(
                "Error",
                "This table has no primary key."
            )
            return

        columns = list(
            self.tree["columns"]
        )

        values = self.tree.item(
            selected[0],
            "values"
        )

        row_data = dict(
            zip(
                columns,
                values
            )
        )

        window = tk.Toplevel(self.root)

        window.title(
            f"Edit - {self.current_table}"
        )

        window.geometry(
            "500x500"
        )

        container = ttk.Frame(window)

        container.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        entries = {}

        table_info = self.get_table_info()

        type_map = {
            row[1]: row[2]
            for row in table_info
        }

        for index, column in enumerate(columns):
            ttk.Label(
                container,
                text=f"{column} ({type_map.get(column, '')})"
            ).grid(
                row=index,
                column=0,
                sticky="w",
                pady=5
            )

            entry = ttk.Entry(
                container,
                width=40
            )

            value = row_data[column]

            if value != "NULL":
                entry.insert(
                    0,
                    value
                )

            entry.grid(
                row=index,
                column=1,
                sticky="ew",
                pady=5,
                padx=(10, 0)
            )

            if column == primary_key:
                entry.configure(
                    state="disabled"
                )

            entries[column] = entry

        container.columnconfigure(
            1,
            weight=1
        )

        def save():
            try:
                update_columns = [
                    column
                    for column in columns
                    if column != primary_key
                ]

                set_clause = ", ".join(
                    f'"{column}" = ?'
                    for column in update_columns
                )

                update_values = []

                for column in update_columns:
                    value = entries[column].get()

                    if value == "":
                        value = None

                    update_values.append(value)

                primary_value = row_data[
                    primary_key
                ]

                update_values.append(
                    primary_value
                )

                sql = f"""
                    UPDATE "{self.current_table}"
                    SET {set_clause}
                    WHERE "{primary_key}" = ?
                """

                self.conn.execute(
                    sql,
                    update_values
                )

                self.conn.commit()

                window.destroy()

                self.load_table_data()

            except Exception as e:
                messagebox.showerror(
                    "Update Error",
                    str(e)
                )

        ttk.Button(
            container,
            text="Save Changes",
            command=save
        ).grid(
            row=len(columns),
            column=0,
            columnspan=2,
            pady=20
        )

    def delete_row(self):
        if not self.current_table:
            return

        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a row."
            )
            return

        primary_key = self.get_primary_key()

        if not primary_key:
            messagebox.showerror(
                "Error",
                "This table has no primary key."
            )
            return

        columns = list(
            self.tree["columns"]
        )

        values = self.tree.item(
            selected[0],
            "values"
        )

        pk_index = columns.index(
            primary_key
        )

        pk_value = values[
            pk_index
        ]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete row?\n\n"
            f"{primary_key} = {pk_value}"
        )

        if not confirm:
            return

        try:
            sql = f"""
                DELETE FROM "{self.current_table}"
                WHERE "{primary_key}" = ?
            """

            self.conn.execute(
                sql,
                (pk_value,)
            )

            self.conn.commit()

            self.load_table_data()

        except Exception as e:
            messagebox.showerror(
                "Delete Error",
                str(e)
            )

    # =========================
    # Helpers
    # =========================

    def refresh_table(self):
        if self.current_table:
            self.load_table_data()

    def clear_tree(self):
        self.tree.delete(
            *self.tree.get_children()
        )

        self.tree["columns"] = []

    def get_table_info(self):
        cursor = self.conn.cursor()

        cursor.execute(
            f'PRAGMA table_info("{self.current_table}")'
        )

        return cursor.fetchall()

    def get_primary_key(self):
        table_info = self.get_table_info()

        for column in table_info:
            if column[5] > 0:
                return column[1]

        return None


if __name__ == "__main__":
    root = tk.Tk()

    app = SQLiteManager(root)

    root.mainloop()