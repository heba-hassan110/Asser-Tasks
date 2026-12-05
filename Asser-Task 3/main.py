"""Desktop interface for comparing two prompts about the same topic."""

from queue import Empty, Queue
from threading import Thread
import tkinter as tk
from tkinter import font

from comparator import ComparisonError, MODEL, complete, load_api_key, make_prompts


BG = "#101827"
CARD = "#172336"
INSET = "#111d2f"
BORDER = "#30405a"
TEXT = "#f1f5ff"
MUTED = "#b4c2d7"
TEAL = "#87edcf"
VIOLET = "#c3b9ff"
ERROR = "#ffb0b4"


def money(amount):
    return f"${amount:,.8f}"


class ResultCard(tk.Frame):
    def __init__(self, parent, app, title, accent):
        super().__init__(parent, bg=CARD, padx=15, pady=12,
                         highlightbackground=BORDER, highlightthickness=1)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1, minsize=84)
        app.label(self, title, size=15, bold=True, fg=accent).grid(sticky="w")

        self.prompt = app.label(self, "", fg=MUTED, justify="left", height=5)
        self.prompt.grid(row=1, column=0, sticky="ew", pady=(3, 8))
        self.bind("<Configure>", self.wrap_prompt)

        app.label(self, "Response", bold=True).grid(row=2, column=0, sticky="w", pady=(0, 4))
        reply_box = tk.Frame(self, bg=INSET)
        reply_box.grid(row=3, column=0, sticky="nsew")
        self.response = tk.Text(
            reply_box, wrap="word", bg=INSET, fg=TEXT, relief="flat", bd=0,
            padx=9, pady=8, font=(app.family, 11), height=4, width=1,
            selectbackground=BORDER, selectforeground=TEXT,
        )
        scrollbar = tk.Scrollbar(reply_box, command=self.response.yview, takefocus=False)
        self.response.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.response.pack(side="left", fill="both", expand=True)

        metrics = tk.Frame(self, bg=CARD)
        metrics.grid(row=4, column=0, sticky="ew", pady=(10, 0))
        self.metrics = []
        for column, label in enumerate(("Input tokens", "Output tokens", "Total tokens", "Est. cost")):
            metrics.columnconfigure(column, weight=1)
            tile = tk.Frame(metrics, bg=CARD)
            tile.grid(row=0, column=column, sticky="ew")
            app.label(tile, label, size=9, fg=MUTED).pack(anchor="w")
            value = app.label(tile, "—", bold=True, fg=accent)
            value.pack(anchor="w")
            self.metrics.append(value)
        self.reset("Compare a topic to see the response here.")

    def wrap_prompt(self, event):
        self.prompt.configure(wraplength=max(event.width - 34, 1))

    def show_text(self, text):
        self.response.configure(state="normal")
        self.response.delete("1.0", "end")
        self.response.insert("1.0", text)
        self.response.configure(state="disabled")

    def reset(self, text):
        self.show_text(text)
        for value in self.metrics:
            value.configure(text="—")

    def show_completion(self, result):
        self.show_text(result.text + ("\n\n[Response reached the output limit.]" if result.truncated else ""))
        values = (f"{result.input_tokens:,}", f"{result.output_tokens:,}",
                  f"{result.total_tokens:,}", money(result.estimated_cost))
        for label, value in zip(self.metrics, values):
            label.configure(text=value)


class ComparatorApp:
    def __init__(self, root):
        self.root = root
        self.results = Queue()
        self.completed = {}
        self.errors = {}
        self.family = "Inter" if "Inter" in font.families(root) else "Segoe UI"
        root.title("Prompt Cost Comparator")
        root.geometry("1100x695")
        root.minsize(850, 580)
        root.configure(bg=BG)

        body = tk.Frame(root, bg=BG, padx=25, pady=17)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.rowconfigure(3, weight=1)

        header = tk.Frame(body, bg=BG)
        header.grid(row=0, column=0, sticky="ew")
        self.label(header, "Prompt Cost Comparator", size=26, bold=True, bg=BG).pack(side="left")
        self.label(header, f"Model  {MODEL}", fg=TEAL, bg=BG).pack(side="right", pady=(8, 0))

        controls = tk.Frame(body, bg=BG)
        controls.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        controls.columnconfigure(0, weight=1)
        self.label(controls, "Topic", fg=MUTED, bg=BG).grid(row=0, column=0, sticky="w", pady=(0, 5))
        self.topic = tk.StringVar(value="Edge Computing")
        self.entry = tk.Entry(
            controls, textvariable=self.topic, font=(self.family, 12),
            bg=INSET, fg=TEXT, disabledbackground=INSET, disabledforeground=MUTED,
            insertbackground=TEXT, relief="flat", highlightthickness=1,
            highlightbackground=BORDER, highlightcolor=TEAL,
        )
        self.entry.grid(row=1, column=0, sticky="ew", ipady=7)
        self.button = tk.Button(
            controls, text="Compare prompts", command=self.compare, bg=TEAL, fg=BG,
            activebackground="#b2f4df", activeforeground=BG, disabledforeground="#3b6761",
            font=(self.family, 10, "bold"), relief="flat", padx=13, cursor="hand2",
        )
        self.button.grid(row=1, column=1, sticky="ns", padx=(9, 0))
        root.bind("<Return>", self.compare)
        self.entry.focus_set()

        self.status = self.label(body, "Compare a short prompt with a guided version.", fg=MUTED, bg=BG)
        self.status.grid(row=2, column=0, sticky="w", pady=(6, 9))
        gallery = tk.Frame(body, bg=BG)
        gallery.grid(row=3, column=0, sticky="nsew")
        gallery.rowconfigure(0, weight=1)
        self.cards = []
        for index, (title, accent) in enumerate((("A  Basic prompt", TEAL), ("B  Guided prompt", VIOLET))):
            gallery.columnconfigure(index, weight=1, uniform="prompt")
            card = ResultCard(gallery, self, title, accent)
            card.grid(row=0, column=index, sticky="nsew", padx=(0, 5) if index == 0 else (5, 0))
            self.cards.append(card)

        footer = tk.Frame(body, bg=CARD, padx=13, pady=10,
                          highlightbackground=BORDER, highlightthickness=1)
        footer.grid(row=4, column=0, sticky="ew", pady=(10, 0))
        footer.columnconfigure(0, weight=1)
        self.difference = self.label(footer, "Cost difference (B − A)   —", bold=True)
        self.difference.grid(row=0, column=0, sticky="w")
        self.combined = self.label(footer, "Combined estimate   —", fg=MUTED)
        self.combined.grid(row=0, column=1, sticky="e")
        self.label(body, "Estimates use OpenAI standard text token rates.", size=9, fg=MUTED, bg=BG).grid(
            row=5, column=0, sticky="w", pady=(5, 0)
        )
        self.topic.trace_add("write", self.preview_prompts)
        self.preview_prompts()

    def label(self, parent, text, size=10, bold=False, bg=CARD, fg=TEXT, **options):
        return tk.Label(parent, text=text, font=(self.family, size, "bold" if bold else "normal"),
                        bg=bg, fg=fg, anchor="w", padx=0, **options)

    def preview_prompts(self, *_):
        if self.completed or self.errors:
            self.status.configure(text="Compare again to refresh the results for this topic.", fg=MUTED)
            return
        topic = " ".join(self.topic.get().split())[:120] or "[topic]"
        self.show_prompts(make_prompts(topic))

    def show_prompts(self, prompts):
        for card, prompt in zip(self.cards, prompts):
            card.prompt.configure(text=prompt)

    def compare(self, event=None):
        if self.button["state"] == "disabled":
            return
        topic = " ".join(self.topic.get().split())
        if not topic or len(topic) > 120:
            self.status.configure(text="Enter a topic between 1 and 120 characters.", fg=ERROR)
            return
        try:
            key = load_api_key()
        except ComparisonError as error:
            self.status.configure(text=str(error), fg=ERROR)
            return

        prompts = make_prompts(topic)
        self.completed.clear()
        self.errors.clear()
        self.show_prompts(prompts)
        self.difference.configure(text="Cost difference (B − A)   —")
        self.combined.configure(text="Combined estimate   —")
        self.status.configure(text="Comparing both prompts…", fg=MUTED)
        self.entry.configure(state="disabled")
        self.button.configure(state="disabled")
        for card in self.cards:
            card.reset("Waiting for OpenAI…")
        Thread(target=self.run_comparison, args=(prompts, key), daemon=True).start()
        self.root.after(60, self.receive_result)

    def run_comparison(self, prompts, key):
        for index, prompt in enumerate(prompts):
            try:
                result = complete(prompt, key)
            except ComparisonError as error:
                result = error
            self.results.put((index, result))

    def receive_result(self):
        try:
            index, result = self.results.get_nowait()
        except Empty:
            self.root.after(60, self.receive_result)
            return
        if isinstance(result, ComparisonError):
            self.errors[index] = result
            self.cards[index].show_text(str(result))
        else:
            self.completed[index] = result
            self.cards[index].show_completion(result)

        if len(self.completed) + len(self.errors) < len(self.cards):
            self.root.after(60, self.receive_result)
            return
        self.button.configure(state="normal")
        self.entry.configure(state="normal")
        if self.errors:
            self.status.configure(text="Comparison incomplete. See the response panels for details.", fg=ERROR)
            return
        self.status.configure(text="Comparison complete.", fg=TEAL)
        a, b = (self.completed[index].estimated_cost for index in range(len(self.cards)))
        delta = b - a
        sign = "−" if delta < 0 else "+" if delta > 0 else ""
        self.difference.configure(text=f"Cost difference (B − A)   {sign}{money(abs(delta))}")
        self.combined.configure(text=f"Combined estimate   {money(a + b)}")


if __name__ == "__main__":
    window = tk.Tk()
    ComparatorApp(window)
    window.mainloop()
