import http.client
import json
import tkinter as tk
from tkinter import StringVar, Frame, Button, Entry, Scrollbar, Text
import threading


class SearchApp:
    def __init__(self, root):
        self.root = root
        self.root.geometry("700x500")
        self.root.title("mimi")


        main_frame = Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)


        search_frame = Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=5)

        self.entry_var = StringVar()
        self.entry = Entry(search_frame, textvariable=self.entry_var, width=60, font=("Arial", 12))
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        search_btn = Button(search_frame, text="搜索", command=self.start_search, width=10, font=("Arial", 12))
        search_btn.pack(side=tk.RIGHT)


        result_frame = Frame(main_frame)
        result_frame.pack(fill=tk.BOTH, expand=True, pady=10)


        scrollbar = Scrollbar(result_frame, width=20)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.result_text = Text(result_frame, font=("Arial", 10), yscrollcommand=scrollbar.set)
        self.result_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.result_text.yview)

        self.result_text.config(state=tk.NORMAL)
        self.result_text.insert(tk.END, "请输入搜索内容后点击搜索按钮")
        self.result_text.config(state=tk.DISABLED)

    def start_search(self):
        query = self.entry_var.get().strip()
        if not query:
            self.show_message("请输入搜索内容")
            return

        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "搜索中，请稍候...\n\n")
        self.result_text.config(state=tk.DISABLED)
        self.result_text.see(tk.END)


        thread = threading.Thread(target=self.perform_search, args=(query,))
        thread.daemon = True
        thread.start()

    def perform_search(self, query):
        try:
            conn = http.client.HTTPSConnection("metaso.cn")
            payload = json.dumps({
                "q": query,
                "scope": "webpage",
                "size": 10,
                "includeRawContent": False,
                "conciseSnippet": False
            })
            headers = {
                'Authorization': '',
                'Accept': 'application/json',
                'Content-Type': 'application/json'
            }
            conn.request("POST", "/api/v1/search", payload, headers)
            res = conn.getresponse()
            data = res.read()
            result = json.loads(data.decode("utf-8"))


            self.root.after(0, lambda: self.display_results(result))
        except Exception as e:
            self.root.after(0, lambda: self.show_message(f"搜索失败: {str(e)}"))
        finally:
            conn.close()

    def display_results(self, result):
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)

        if "webpages" not in result or not result["webpages"]:
            self.result_text.insert(tk.END, "未找到相关结果", "error")
        else:
            for i, item in enumerate(result["webpages"][:10]):  # 显示前10条
                title = item.get('title', '无标题')
                link = item.get('link', '')
                content = item.get('snippet', '')[:300] + "..." if item.get('snippet') else ""

                self.result_text.insert(tk.END, f"【结果{i + 1}】\n", "title")
                self.result_text.insert(tk.END, f"标题: {title}\n", "link")
                self.result_text.insert(tk.END, f"链接: {link}\n", "content")
                self.result_text.insert(tk.END, f"内容: {content}\n\n", "content")
                self.result_text.insert(tk.END, "-" * 80 + "\n\n", "separator")

        self.result_text.config(state=tk.DISABLED)
        self.result_text.see(tk.END)

    def show_message(self, message):
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, message, "error")
        self.result_text.config(state=tk.DISABLED)
        self.result_text.see(tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = SearchApp(root)


    style_config = {
        "title": {"foreground": "blue", "font": ("Arial", 12, "bold")},
        "link": {"foreground": "green", "font": ("Arial", 10)},
        "content": {"font": ("Arial", 10)},
        "separator": {"foreground": "gray"},
        "error": {"foreground": "red", "font": ("Arial", 12, "bold")}
    }

    for (tag_name, style) in style_config.items():
        app.result_text.tag_config(tag_name, **style)

    root.mainloop()