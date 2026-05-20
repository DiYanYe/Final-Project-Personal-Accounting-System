import datetime
import os
import tkinter as tk
from tkinter import messagebox, ttk

from tkcalendar import DateEntry

from Account import Account
from record import Record
from statistic import EXPENSE_CATEGORIES, INCOME_CATEGORIES, StatisticWindow
from ai import AISummaryWindow


class AccountGUI:
    def __init__(self, master):
        '''创建登录UI窗口'''
        self.master = master
        master.title("登录 / 注册")
        master.resizable(False, False)

        self.acct = Account()  # 创建一个 Account 类的实例并赋给 self.acct，用于管理用户注册/登录等账户逻辑。

        tk.Label(master, text="用户名:").grid(row=0, column=0, padx=8, pady=6)
        self.entry_username = tk.Entry(master)
        self.entry_username.grid(row=0, column=1, padx=8, pady=6)

        tk.Label(master, text="密码:").grid(row=1, column=0, padx=8, pady=6)
        self.entry_password = tk.Entry(master, show="*")
        self.entry_password.grid(row=1, column=1, padx=8, pady=6)
        self.entry_password.bind("<Return>", lambda event: self.on_login())  # 优化用户体验：按Enter执行登录操作

        btn_frame = tk.Frame(master)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=8)

        tk.Button(btn_frame, text="登录", width=10, command=self.on_login).pack(side=tk.LEFT, padx=6)
        tk.Button(btn_frame, text="注册", width=10, command=self.on_register).pack(side=tk.LEFT, padx=6)
        tk.Button(btn_frame, text="查看用户", width=10, command=self.on_show_users).pack(side=tk.LEFT, padx=6)

    def on_register(self):
        '''点击“注册后”，获取用户输入，先判断用户是否存在，再进行注册'''
        username = self.entry_username.get().strip()
        password = self.entry_password.get().strip()
        if self.acct.is_user_exists(username):
            messagebox.showerror("错误", "用户名已存在")
            return

        ok = self.acct.register_user(username, password)
        if ok:
            messagebox.showinfo("成功", "注册成功")
        else:
            messagebox.showerror("失败", "注册失败：用户名或密码非法")

    def on_login(self):
        '''点击“登录”后，获取用户输入，先判断用户是否存在，再进行登录'''
        username = self.entry_username.get().strip()
        password = self.entry_password.get().strip()
        if not self.acct.is_user_exists(username):
            messagebox.showerror("错误", "用户不存在")
            return

        ok = self.acct.login_user(username, password)
        if ok:
            self.master.withdraw()
            MainWindow(self.master, self.acct, username)
        else:
            messagebox.showerror("失败", "登录失败：用户名或密码错误")

    def on_show_users(self):
        '''查看已经注册的用户列表'''
        users = self.acct.load_users()
        usernames = []
        for user in users:
            parts = user.split(",")
            if parts and parts[0].strip():
                usernames.append(parts[0].strip())
        display = "\n".join(usernames) if usernames else "当前没有已注册的用户"
        messagebox.showinfo("用户列表", display)


class MainWindow:
    def __init__(self, parent, acct: Account, username: str):
        self.parent = parent
        self.acct = acct
        self.username = username
        self.current_filter = (None, None, None)

        users_dir = os.path.join(self.acct.data_dir, "UsersFile")
        os.makedirs(users_dir, exist_ok=True)
        user_file = os.path.join(users_dir, f"{username}.csv")
        self.rec = Record(user_file)

        # 创建主界面窗口
        self.win = tk.Toplevel(self.parent)
        self.win.title(f"主界面 - {username}")
        self.win.geometry("1100x700")
        self.win.minsize(980, 640)
        
        # 创建顶部显示收入、支出和结余的区域
        header = tk.Frame(self.win)
        header.pack(fill=tk.X, padx=10, pady=8)

        # 创建显示收入、支出和结余的标签
        self.lbl_income = tk.Label(header, text="收入: 0.00", anchor="w")
        self.lbl_income.pack(side=tk.LEFT, padx=(0, 18))
        self.lbl_expense = tk.Label(header, text="支出: 0.00", anchor="w")
        self.lbl_expense.pack(side=tk.LEFT, padx=(0, 18))
        self.lbl_balance = tk.Label(header, text="结余: 0.00", anchor="w")
        self.lbl_balance.pack(side=tk.LEFT, padx=(0, 18))

        # 创建记录显示区域
        tree_frame = tk.Frame(self.win)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 8))

        # 创建 Treeview 显示记录
        columns = ("date", "sign", "category", "amount", "note")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=18, selectmode="extended")
        self.tree.heading("date", text="日期")
        self.tree.heading("sign", text="收支")
        self.tree.heading("category", text="类型")
        self.tree.heading("amount", text="金额")
        self.tree.heading("note", text="备注")
        self.tree.column("date", width=120, anchor="center")
        self.tree.column("sign", width=70, anchor="center")
        self.tree.column("category", width=120, anchor="center")
        self.tree.column("amount", width=100, anchor="center")
        self.tree.column("note", width=520, anchor="w")

        # 添加垂直滚动条
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)


        # 创建查询条件区域
        query_frame = tk.LabelFrame(self.win, text="查询")
        query_frame.pack(fill=tk.X, padx=10, pady=(0, 8))

        # 创建时间筛选相关控件
        self.time_filter_var = tk.BooleanVar(value=True)
        tk.Checkbutton(query_frame, text="启用时间筛选", variable=self.time_filter_var, command=self._toggle_time_filter).grid(row=0, column=0, padx=6, pady=8)
        
        # 时间筛选的开始和结束日期选择控件
        tk.Label(query_frame, text="开始日期").grid(row=0, column=1, padx=6, pady=8)
        self.date_query_start = DateEntry(query_frame, date_pattern="yyyy-mm-dd")
        self.date_query_start.set_date(datetime.date.today())
        self.date_query_start.grid(row=0, column=2, padx=6, pady=8)

        tk.Label(query_frame, text="结束日期").grid(row=0, column=3, padx=6, pady=8)
        self.date_query_end = DateEntry(query_frame, date_pattern="yyyy-mm-dd")
        self.date_query_end.set_date(datetime.date.today())
        self.date_query_end.grid(row=0, column=4, padx=6, pady=8)

        # 收支类型筛选的下拉框
        tk.Label(query_frame, text="收支类型").grid(row=0, column=5, padx=6, pady=8)
        self.combo_query_category = ttk.Combobox(
            query_frame,
            values=("全部", "全部收入", "全部支出") + INCOME_CATEGORIES + EXPENSE_CATEGORIES,
            width=16,
            state="readonly",
        )
        self.combo_query_category.current(0)
        self.combo_query_category.grid(row=0, column=6, padx=6, pady=8)

        # 查询和显示全部按钮
        tk.Button(query_frame, text="查询", width=10, command=self.on_query).grid(row=0, column=7, padx=6, pady=8)
        tk.Button(query_frame, text="显示全部", width=10, command=self.on_show_all).grid(row=0, column=8, padx=6, pady=8)

        # 创建“记一笔”区域
        form_frame = tk.LabelFrame(self.win, text="记一笔")
        form_frame.pack(fill=tk.X, padx=10, pady=(0, 8))

        # 记一笔区域的输入控件
        # 日期选择控件
        tk.Label(form_frame, text="日期").grid(row=0, column=0, padx=6, pady=8)
        self.date_entry = DateEntry(form_frame, date_pattern="yyyy-mm-dd")
        self.date_entry.set_date(datetime.date.today())
        self.date_entry.grid(row=0, column=1, padx=6, pady=8)

        # 收支类型选择的下拉框
        tk.Label(form_frame, text="收支").grid(row=0, column=2, padx=6, pady=8)
        self.combo_sign = ttk.Combobox(form_frame, values=("+", "-"), width=5, state="readonly")
        self.combo_sign.current(0)
        self.combo_sign.grid(row=0, column=3, padx=6, pady=8)
        self.combo_sign.bind("<<ComboboxSelected>>", self._on_sign_change)

        # 类型选择的下拉框
        tk.Label(form_frame, text="类型").grid(row=0, column=4, padx=6, pady=8)
        self.combo_category = ttk.Combobox(form_frame, values=INCOME_CATEGORIES, width=16, state="readonly")
        self.combo_category.current(0)
        self.combo_category.grid(row=0, column=5, padx=6, pady=8)

        # 金额输入框
        tk.Label(form_frame, text="金额").grid(row=0, column=6, padx=6, pady=8)
        self.entry_amount = tk.Entry(form_frame, width=14)
        self.entry_amount.grid(row=0, column=7, padx=6, pady=8)

        # 备注输入框
        tk.Label(form_frame, text="备注").grid(row=0, column=8, padx=6, pady=8)
        self.entry_note = tk.Entry(form_frame, width=30)
        self.entry_note.grid(row=0, column=9, padx=6, pady=8)

        # 创建操作按钮区域
        action_frame = tk.Frame(self.win)
        action_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        tk.Button(action_frame, text="删除选中", width=12, command=self.delete_selected).pack(side=tk.LEFT, padx=(0, 8))
        tk.Button(action_frame, text="记一笔", width=12, command=self.add_record).pack(side=tk.LEFT, padx=(0, 8))
        tk.Button(action_frame, text="统计", width=12, command=self.open_statistics).pack(side=tk.LEFT,padx=(0, 8))
        tk.Button(action_frame, text="问问AI", width=12, command=self.open_ai_summary).pack(side=tk.LEFT, padx=(0, 8))

        # 设置窗口关闭事件处理，确保关闭主界面时能正确返回登录界面
        self.win.protocol("WM_DELETE_WINDOW", self.on_close)
        self._show_records(*self.current_filter)

    def _on_sign_change(self, event=None):
        '''根据收支类型的选择动态更新类型下拉框的选项'''
        if self.combo_sign.get() == "+":
            self.combo_category.configure(values=INCOME_CATEGORIES)
            self.combo_category.current(0)
        else:
            self.combo_category.configure(values=EXPENSE_CATEGORIES)
            self.combo_category.current(0)

    def _matches_filter(self, record, start_date, end_date, category, sign=None):
        '''检查记录是否符合查询条件 - 时间范围、类型和收支'''
        if start_date and (len(record) == 0 or record[0] < start_date):
            return False
        if end_date and (len(record) == 0 or record[0] > end_date):
            return False
        if category and (len(record) < 2 or record[1] != category):
            return False
        if sign and (len(record) < 3 or record[2] != sign):
            return False
        return True

    def _collect_visible_records(self, start_date=None, end_date=None, category=None, sign=None):
        '''根据查询条件收集需要显示的记录，返回一个包含记录索引和记录内容的元组'''
        visible_records = []
        for index, record in enumerate(self.rec.load_records()):
            if self._matches_filter(record, start_date, end_date, category, sign):
                visible_records.append((index, record))
        return visible_records

    def _toggle_time_filter(self):
        '''启用或禁用时间筛选，并根据状态更新日期选择控件的可用性'''
        state = tk.NORMAL if self.time_filter_var.get() else tk.DISABLED
        self.date_query_start.configure(state=state)
        self.date_query_end.configure(state=state)

    def _update_tree(self, records_with_index):
        '''更新 Treeview 显示的记录内容，首先清空现有内容，然后插入符合条件的记录'''
        for item in self.tree.get_children():
            self.tree.delete(item)

        for index, record in records_with_index:
            date = record[0] if len(record) > 0 else ""
            category = record[1] if len(record) > 1 else ""
            sign = record[2] if len(record) > 2 else ""
            amount = record[3] if len(record) > 3 else ""
            note = record[4] if len(record) > 4 else ""
            self.tree.insert("", tk.END, iid=str(index), values=(date, sign, category, amount, note))

    def _update_summary(self, records):
        '''根据当前显示的记录计算收入、支出和结余，并更新顶部的标签显示相应的金额'''
        income_total = 0.0
        expense_total = 0.0
        for record in records:
            if len(record) < 4:
                continue
            try:
                amount = float(record[3])
            except (TypeError, ValueError):
                continue
            sign = record[2] if len(record) > 2 else ""
            if sign == "+":
                income_total += amount
            elif sign == "-":
                expense_total += amount

        balance = income_total - expense_total
        self.lbl_income.config(text=f"收入: {income_total:.2f}")
        self.lbl_expense.config(text=f"支出: {expense_total:.2f}")
        self.lbl_balance.config(text=f"结余: {balance:.2f}")

    def _show_records(self, start_date=None, end_date=None, category=None, sign=None):
        '''根据查询条件显示记录，首先将当前的查询条件保存到 self.current_filter，然后收集符合条件的记录并更新 Treeview 和顶部的金额显示'''
        self.current_filter = (start_date, end_date, category, sign)
        visible_records = self._collect_visible_records(start_date, end_date, category, sign)
        self._update_tree(visible_records)
        self._update_summary([record for _, record in visible_records])

    # def refresh(self):
    #     """刷新当前显示的记录，重新应用当前的查询条件来更新显示内容和金额统计"""
    #     self._show_records(*self.current_filter)

    def on_query(self):
        '''点击查询按钮后，根据用户选择的查询条件来过滤记录并显示，首先检查时间筛选是否启用，如果启用则获取开始和结束日期，并验证日期范围的合法性；然后根据类型筛选的选择来确定需要显示的记录，最后调用 _show_records 方法来更新显示内容和金额统计'''
        if self.time_filter_var.get():
            start_date = self.date_query_start.get_date().isoformat()
            end_date = self.date_query_end.get_date().isoformat()
            if start_date > end_date:
                messagebox.showerror("错误", "开始日期不能晚于结束日期")
                return
        else:
            start_date = None
            end_date = None

        category = self.combo_query_category.get().strip()
        if category == "全部":
            category = None
        elif category == "全部收入":
            self._show_records(start_date, end_date, None, "+")
            return
        elif category == "全部支出":
            self._show_records(start_date, end_date, None, "-")
            return
        self._show_records(start_date, end_date, category)

    def on_show_all(self):
        '''点击显示全部按钮后，重置查询条件并显示所有记录，首先取消时间筛选的启用状态，然后将日期选择控件设置为默认值，最后将类型筛选的下拉框设置为“全部”，并调用 _show_records 方法来显示所有记录和更新金额统计'''
        self.combo_query_category.current(0)
        self._show_records(None, None, None)

    def add_record(self):
        '''点击记一笔按钮后，获取用户输入的记录信息，进行必要的验证和检查，如果输入合法则将记录添加到数据文件中，并刷新显示内容；首先尝试从日期选择控件获取日期，如果失败则从文本输入框获取日期；然后获取收支类型、类别、金额和备注等信息，并进行非空检查；接着验证金额是否为数字且大于0；最后根据收支类型检查类别是否合法，如果所有验证通过则调用 Record 类的 add_record 方法来添加记录，并清空输入框和重置日期选择控件，最后调用 refresh 方法来更新显示内容和金额统计'''
        try:
            date_text = self.date_entry.get_date().isoformat()
        except Exception:
            date_text = self.date_entry.get().strip()

        sign = self.combo_sign.get().strip()
        category = self.combo_category.get().strip()
        amount_text = self.entry_amount.get().strip()
        note = self.entry_note.get().strip()

        if not date_text or not sign or not category or not amount_text:
            messagebox.showerror("错误", "请填写完整的日期、收支、类型和金额")
            return

        try:
            amount_value = float(amount_text)
        except ValueError:
            messagebox.showerror("错误", "金额必须是数字")
            return

        if amount_value <= 0:
            messagebox.showerror("错误", "金额必须大于 0")
            return

        if sign == "+" and category not in INCOME_CATEGORIES:
            messagebox.showerror("错误", "收入只能选择收入类型")
            return
        if sign == "-" and category not in EXPENSE_CATEGORIES:
            messagebox.showerror("错误", "支出只能选择支出类型")
            return

        self.rec.add_record([date_text, category, sign, f"{amount_value:g}", note])
        self.entry_amount.delete(0, tk.END)
        self.entry_note.delete(0, tk.END)
        self.date_entry.set_date(datetime.date.today())
        self._show_records(*self.current_filter)

    def delete_selected(self):
        '''点击删除选中按钮后，获取用户在 Treeview 中选择的记录，如果没有选择则提示用户选择记录；如果有选择则弹出确认对话框询问用户是否确定删除选中的记录；如果用户确认删除，则获取选中记录的索引，并调用 Record 类的 delete_record 方法来删除对应的记录；最后调用 refresh 方法来更新显示内容和金额统计'''
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showinfo("提示", "请选择要删除的记录")
            return

        if not messagebox.askyesno("确认", "确定删除选中的记录吗？"):
            return

        indices = sorted((int(item) for item in selected_items), reverse=True)
        for record_index in indices:
            self.rec.delete_record(record_index)
        self._show_records(*self.current_filter)

    def open_statistics(self):
        '''点击统计按钮后，打开统计分析窗口，传递当前用户的记录数据和用户名，以便在统计窗口中进行数据分析和展示'''
        StatisticWindow(self.win, self.rec, self.username)

    def open_ai_summary(self):
        '''点击问问AI按钮后，打开AI总结窗口，传递当前用户的记录数据和用户名，以便在AI总结窗口中进行数据分析和生成总结内容'''
        AISummaryWindow(self.win, self.rec, self.username)

    def on_close(self):
        '''当用户尝试关闭主界面窗口时，先销毁当前窗口，然后显示登录界面，确保用户能够正确返回登录界面而不是直接退出程序'''
        try:
            self.win.destroy()
        except Exception:
            pass
        try:
            self.parent.deiconify()
        except Exception:
            pass


