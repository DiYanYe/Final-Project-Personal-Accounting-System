import datetime
from collections import defaultdict
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from matplotlib import rcParams
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from tkcalendar import DateEntry


INCOME_CATEGORIES = ("工资奖金", "人情红包", "收转帐", "其他收入")
EXPENSE_CATEGORIES = ("餐饮支出", "服饰支出", "交通支出", "购物支出", "教育支出", "娱乐支出", "医疗支出", "其他支出")

rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Arial Unicode MS"]
rcParams["axes.unicode_minus"] = False


def _safe_date(record):
    '''尝试从记录中解析日期，失败时返回None'''
    if len(record) == 0:
        return None
    try:
        return datetime.date.fromisoformat(record[0])
    except (TypeError, ValueError):
        return None


def _safe_amount(record):
    '''尝试从记录中解析金额，失败时返回None'''
    if len(record) < 4:
        return None
    try:
        return float(record[3])
    except (TypeError, ValueError):
        return None


def monthly_totals(records, year):
    '''计算指定年份每个月的收入和支出总额，返回两个长度为12的列表'''
    income = [0.0] * 12
    expense = [0.0] * 12
    for record in records:
        date_obj = _safe_date(record)
        amount = _safe_amount(record)
        if date_obj is None or amount is None or date_obj.year != year:
            continue
        sign = record[2] if len(record) > 2 else ""
        if sign == "+":
            income[date_obj.month - 1] += amount
        elif sign == "-":
            expense[date_obj.month - 1] += amount
    return income, expense


def category_totals(records, target_date, period):
    '''计算指定日期的收入和支出按类别的总额，返回两个列表，分别包含收入和支出类别及对应金额'''
    if period == "月":
        matcher = lambda date_obj: date_obj and date_obj.year == target_date.year and date_obj.month == target_date.month
    else:
        matcher = lambda date_obj: date_obj and date_obj == target_date

    income = defaultdict(float)
    expense = defaultdict(float)
    for record in records:
        date_obj = _safe_date(record)
        amount = _safe_amount(record)
        if date_obj is None or amount is None or not matcher(date_obj):
            continue

        category = record[1] if len(record) > 1 else ""
        sign = record[2] if len(record) > 2 else ""
        if sign == "+" and category in INCOME_CATEGORIES:
            income[category] += amount
        elif sign == "-" and category in EXPENSE_CATEGORIES:
            expense[category] += amount

    ordered_income = [(category, income[category]) for category in INCOME_CATEGORIES if income[category] > 0]
    ordered_expense = [(category, expense[category]) for category in EXPENSE_CATEGORIES if expense[category] > 0]
    return ordered_income, ordered_expense


class StatisticWindow:
    def __init__(self, parent, record, username: str):
        self.parent = parent
        self.record = record
        self.username = username

        self.win = tk.Toplevel(self.parent)
        self.win.title(f"统计 - {username}")
        self.win.geometry("980x720")
        self.win.minsize(900, 640)

        control_frame = tk.LabelFrame(self.win, text="统计条件")
        control_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Label(control_frame, text="统计类型").grid(row=0, column=0, padx=6, pady=8)
        self.period_var = tk.StringVar(value="年")
        self.period_combo = ttk.Combobox(control_frame, textvariable=self.period_var, values=("年", "月", "日"), state="readonly", width=10)
        self.period_combo.grid(row=0, column=1, padx=6, pady=8)
        self.period_combo.bind("<<ComboboxSelected>>", lambda event: self.render())

        tk.Label(control_frame, text="选择日期").grid(row=0, column=2, padx=6, pady=8)
        self.date_entry = DateEntry(control_frame, date_pattern="yyyy-mm-dd")
        self.date_entry.set_date(datetime.date.today())
        self.date_entry.grid(row=0, column=3, padx=6, pady=8)
        self.date_entry.bind("<<DateEntrySelected>>", lambda event: self.render())

        tk.Button(control_frame, text="生成图表", width=12, command=self.render).grid(row=0, column=4, padx=6, pady=8)
        tk.Button(control_frame, text="保存图片", width=12, command=self.save_image).grid(row=0, column=5, padx=6, pady=8)

        self.chart_frame = tk.Frame(self.win)
        self.chart_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        self.canvas = None
        self.figure = None
        self.render()

    def _clear_chart(self):
        '''清除当前图表，释放资源'''
        if self.canvas is not None:
            widget = self.canvas.get_tk_widget()
            widget.destroy()
            self.canvas = None
        if self.figure is not None:
            self.figure.clf()
            self.figure = None

    def _draw_figure(self, figure):
        '''在窗口中显示给定的matplotlib图表，之前的图表会被清除'''
        self._clear_chart()
        self.figure = figure
        self.canvas = FigureCanvasTkAgg(figure, master=self.chart_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def save_image(self):
        '''将当前图表保存为图片文件，支持PNG、PDF、SVG等格式'''
        if self.figure is None:
            messagebox.showinfo("提示", "请先生成图表")
            return

        default_name = f"{self.username}_{self.period_var.get()}统计图.png"
        file_path = filedialog.asksaveasfilename(
            parent=self.win,
            title="保存统计图",
            defaultextension=".png",
            initialfile=default_name,
            filetypes=[("PNG 图片", "*.png"), ("PDF 文件", "*.pdf"), ("SVG 文件", "*.svg"), ("所有文件", "*.*")],
        )
        if not file_path:
            return

        try:
            self.figure.savefig(file_path, bbox_inches="tight")
        except Exception as exc:
            messagebox.showerror("保存失败", f"图片保存失败：{exc}")
        else:
            messagebox.showinfo("成功", f"图片已保存到\n{file_path}")

    def render(self):
        '''根据当前选择的统计类型和日期，从记录中计算数据并生成相应的图表'''
        period = self.period_var.get()
        selected_date = self.date_entry.get_date()
        records = self.record.load_records()

        if period == "年":
            self._render_year(records, selected_date.year)
        elif period == "月":
            self._render_category_pies(records, selected_date, "月")
        else:
            self._render_category_pies(records, selected_date, "日")

    def _render_year(self, records, year):
        '''计算指定年份每个月的收入和支出总额，并生成柱状图显示'''
        income, expense = monthly_totals(records, year)

        figure = Figure(figsize=(9, 6), dpi=100)
        axis = figure.add_subplot(111)
        months = list(range(1, 13))
        bar_width = 0.38

        income_bars = axis.bar([month - bar_width / 2 for month in months], income, width=bar_width, label="收入", color="#2f7ed8")
        expense_bars = axis.bar([month + bar_width / 2 for month in months], expense, width=bar_width, label="支出", color="#f45b5b")
        axis.set_title(f"{year} 年收支统计")
        axis.set_xlabel("月份")
        axis.set_ylabel("金额")
        axis.set_xticks(months)
        axis.set_xticklabels([f"{month}月" for month in months])
        axis.legend()
        axis.grid(axis="y", linestyle="--", alpha=0.3)
        axis.bar_label(income_bars, fmt="%.2f", padding=3)
        axis.bar_label(expense_bars, fmt="%.2f", padding=3)

        max_value = max(income + expense, default=0)
        axis.set_ylim(0, max_value * 1.15 if max_value > 0 else 1)
        figure.tight_layout()
        self._draw_figure(figure)

    def _render_category_pies(self, records, selected_date, period):
        '''计算指定日期的收入和支出按类别的总额，并生成两个饼图显示收入和支出的构成比例'''
        income_items, expense_items = category_totals(records, selected_date, period)
        figure = Figure(figsize=(9, 6), dpi=100)
        income_axis = figure.add_subplot(121)
        expense_axis = figure.add_subplot(122)

        if period == "月":
            title_prefix = f"{selected_date.year} 年 {selected_date.month} 月"
        else:
            title_prefix = selected_date.isoformat()

        self._draw_pie(income_axis, income_items, f"{title_prefix} 收入构成", "总收入")
        self._draw_pie(expense_axis, expense_items, f"{title_prefix} 支出构成", "总支出")
        figure.tight_layout()
        self._draw_figure(figure)

    def _draw_pie(self, axis, items, title, total_label):
        '''在指定的坐标轴上绘制一个饼图，显示给定类别及金额的数据，标题为title，如果数据为空则显示“无数据”提示'''
        axis.set_title(title)
        if not items:
            axis.text(0.5, 0.5, "无数据", ha="center", va="center", fontsize=12)
            axis.axis("off")
            return

        labels = [item[0] for item in items]
        values = [item[1] for item in items]
        axis.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
        total = sum(values)
        axis.text(0, 0, f"{total_label}\n{total:.2f}", ha="center", va="center", fontsize=12, fontweight="bold")
        axis.axis("equal")
