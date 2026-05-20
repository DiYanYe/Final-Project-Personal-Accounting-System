import tkinter as tk
from openai import OpenAI


client = OpenAI(
    api_key='sk-XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX(替换为你的API密钥)',
    base_url="https://api.deepseek.com")

def communicate_with_ai(user_query, user_records=None):
    '''与AI模型进行对话，传入用户的查询和账单记录，返回AI的回答'''
    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {"role": "system", "content": f"你是一个专业的个人财务助理。用户向你问好时，请先进行自我介绍。请根据用户账本数据和用户问题给出简洁、有用的分析和建议，越简短越好。以下是用户的账单记录：{user_records}"},
            {"role": "user", "content": f"{user_query}"},
        ],
        stream=False,
        reasoning_effort="high",
        extra_body={"thinking": {"type": "enabled"}}
    )
    return response.choices[0].message.content

class AISummaryWindow:
    def __init__(self, parent, record, username):
        self.parent = parent
        self.record = record
        self.username = username

        # 创建AI总结窗口
        self.win = tk.Toplevel(self.parent)
        self.win.title(f"AI对话 - {username}")
        self.win.geometry("600x400")
        self.win.minsize(400, 300)

        # 创建文本框显示AI总结内容
        self.ai_answer_textbox = tk.Text(self.win, wrap=tk.WORD)
        self.ai_answer_textbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.ai_answer_textbox.config(state=tk.DISABLED)
        

        # 创建用户询问输入框和发送按钮（使用 grid 布局，按钮固定在输入框右侧）
        input_frame = tk.Frame(self.win)
        input_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        input_frame.columnconfigure(0, weight=1)

        self.user_input = tk.Entry(input_frame)
        self.user_input.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.user_input.bind("<Return>", lambda event: self.send_user_query())

        self.send_button = tk.Button(input_frame, text="发送", command=self.send_user_query)
        self.send_button.grid(row=0, column=1)
    
    def send_user_query(self):
        '''处理用户输入的查询，调用AI接口获取回答，并显示在文本框中'''
        user_query = self.user_input.get().strip()
        if user_query:
            user_records = self.record.load_records()
            self.ai_answer_textbox.config(state=tk.NORMAL)
            self.ai_answer_textbox.insert(tk.END, f"{self.username}：{user_query}\n\n")
            ai_response = communicate_with_ai(user_query, user_records)
            self.ai_answer_textbox.insert(tk.END, f"AI：{ai_response}\n\n\n")
            self.ai_answer_textbox.config(state=tk.DISABLED)
            self.user_input.delete(0, tk.END)