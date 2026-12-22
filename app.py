import random
from PIL import ImageTk, Image
import json
import os
import tkinter as tk
from tkinter import ttk
import platform
from io import BytesIO

class TAB:
    def __init__(self):
        self.tab_info_all = json.load(open("tab_info.json"))
        self.tab_info = random.choice(self.tab_info_all)
        self.tab_index = self.tab_info_all.index(self.tab_info)

        image = Image.open(f'{os.getcwd()}/tab/{self.tab_index}.png')
        w, h = image.size
        self.new_w = 500
        new_h = int(h * (self.new_w / w))
        image = image.resize((self.new_w, new_h), Image.BICUBIC)
        image = ImageTk.PhotoImage(image)
        self.image_label = tk.Label(root, image=image)
        self.image_label.image = image

        self.text = tk.Label(root, text = "")

        image = Image.open(f'{os.getcwd()}/album_covers/{self.tab_index}.png')
        w1, h1 = image.size
        self.new_w1 = 200
        new_h1 = int(h1 * (self.new_w1 / w1))
        image = image.resize((self.new_w1, new_h1), Image.BICUBIC)
        image = ImageTk.PhotoImage(image)
        self.image_label1 = tk.Label(root, image=image)
        self.image_label1.image = image

        self.text1 = tk.Label(root, text='')
        self.button = tk.Button(root, text='Next', command=lambda: [self.next(), a.next()])
    def next(self):
        self.tab_info = random.choice(self.tab_info_all)
        tab_index = self.tab_info_all.index(self.tab_info)
        
        image = Image.open(f'{os.getcwd()}/tab/{tab_index}.png')
        w, h = image.size
        new_h = int(h * (self.new_w / w))
        image = image.resize((self.new_w, new_h), Image.BICUBIC)
        image = ImageTk.PhotoImage(image)
        self.image_label.configure(image=image)
        self.image_label.image = image

        self.text.configure(text='')

        self.image_label1.pack_forget()
        image = Image.open(f'{os.getcwd()}/album_covers/{tab_index}.png')
        w1, h1 = image.size
        new_h1 = int(h1 * (self.new_w1 / w1))
        image = image.resize((self.new_w1, new_h1), Image.BICUBIC)
        image = ImageTk.PhotoImage(image)
        self.image_label1.configure(image=image)
        self.image_label1.image = image

        self.text1.pack_forget()
        self.button.destroy()
        self.button = tk.Button(root, text='Next', command=lambda: [self.next(), a.next()])

root = tk.Tk()
root.geometry("500x500+400+100")
root.title('TAB HUB')

tab = TAB()

#https://gist.github.com/PoweredTable/508a0acb9ae9a7b633207ad720943dba#file-auto_fill_combobox-py
class AutoFillCombobox(tk.Frame):
    def __init__(self, master, values: list = None, text_variable: tk.StringVar = None,
                 entry_width=10, listbox_length=100, relief="groove", borderwidth=1, *args, **kwargs):
        super().__init__(master, *args, relief=relief, borderwidth=borderwidth, **kwargs)

        self.text_variable = text_variable or tk.StringVar(self)
        self.values = values or []

        self._entry_width = entry_width
        self._listbox_length = listbox_length

        self._dropdown_window = None
        self._dropdown_open = False
        self._listbox = None
        self.attempts = 0
        self._create_widgets()
        self._bind_events()

    def next(self):
        self.attempts = 0
    def _create_widgets(self):
        self.entry = tk.Entry(self, width=self._entry_width, relief="flat", textvariable=self.text_variable)
        self.dropdown_button = tk.Button(self, text='▼', relief="flat", command=self._on_dropdown_button_click)

        self.entry.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        self.dropdown_button.pack(side=tk.RIGHT, fill=tk.BOTH)

    def _bind_events(self):
        self.text_variable.trace_add("write", self._on_entry)

        self.entry.bind("<Up>", lambda *_: self._move_selection(-1))
        self.entry.bind("<Down>", lambda *_: self._move_selection(1))

        self.winfo_toplevel().bind("<Button>", self._on_root_event, add="+")
        self.winfo_toplevel().bind("<Configure>", self._on_root_event, add="+")

    def _on_entry(self, *_) -> None:
        term = self.text_variable.get()
        if not term:
            self.toggle_dropdown(False)
            return

        values = self.filter_values(term)
        if not values:
            self.toggle_dropdown(False)
            return

        self.toggle_dropdown(True)
        self._fill_listbox(values)

    def _on_dropdown_button_click(self) -> None:
        if self._dropdown_open:
            self.toggle_dropdown(False)
            return

        values = self.filter_values(self.text_variable.get())
        self.toggle_dropdown(True)
        self._fill_listbox(values)

    def _on_root_event(self, e) -> None:
        widget = e.widget
        if widget == self.dropdown_button or widget == self.entry:
            return
        self.toggle_dropdown(False)

    def _on_select(self, *_) -> None:
        if self._dropdown_open:
            self.text_variable.set('')
            self.toggle_dropdown(False)
            self.attempts = guess(self._listbox.get(tk.ACTIVE), self.attempts)
    def _on_mouse_over(self, e) -> None:
        widget = e.widget
        x, y = e.x, e.y
        index = widget.nearest(y)

        for i in range(widget.size()):
            self._listbox.selection_clear(i)

        self._listbox.activate(index)
        self._listbox.selection_set(index)

    def _move_selection(self, direction: int) -> None:
        if self._dropdown_open:
            index = self._listbox.curselection()[0] if self._listbox.curselection() else 0
            new_index = max(0, min(self._listbox.size() - 1, index + direction))

            self._listbox.selection_clear(first=index)
            self._listbox.see(new_index)
            self._listbox.selection_set(first=new_index)
            self._listbox.activate(new_index)

    def _fill_listbox(self, values: list[str]) -> None:
        if self._listbox is None:
            return

        self._listbox.delete(0, tk.END)
        for v in values:
            self._listbox.insert(tk.END, v)

        self._listbox.activate(0)
        self._listbox.selection_set(0)

    def _delete(self, _):
        self.text_variable.set('')

    def _create_dropdown_window(self) -> tuple[tk.Listbox, tk.Toplevel]:
        w = tk.Toplevel(self)
        w.wm_overrideredirect(True)

        frame = tk.Frame(w)
        listbox = tk.Listbox(frame)

        listbox.bind_all("<Return>", self._on_select)
        listbox.bind_all("<Control-BackSpace>",self._delete)
        listbox.bind("<Button-1>", self._on_select)
        listbox.bind("<Motion>", self._on_mouse_over)
        listbox.bind("<Enter>", self._on_mouse_over)

        def on_scroll(number, e):
            listbox.yview_scroll(number, "units")
            listbox.after(0, lambda: self._on_mouse_over(e))

        if platform.system() == "Windows":
            listbox.bind("<MouseWheel>", lambda e: on_scroll(-1 if e.delta > 0 else 1, e))
        else:
            listbox.bind("<Button-4>", lambda e: on_scroll(-1, e))
            listbox.bind("<Button-5>", lambda e: on_scroll(1, e))

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=listbox.yview)
        listbox.config(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        listbox.pack(side="left", fill="both", expand=True)

        frame.pack(fill="both", expand=True)
        return listbox, w

    def toggle_dropdown(self, state: bool) -> None:
        if state == self._dropdown_open:
            return

        if state:
            if not self._dropdown_window:
                self._listbox, self._dropdown_window = self._create_dropdown_window()

            width, height = self.winfo_width(), self._listbox_length
            x, y = self.winfo_rootx(), (self.winfo_rooty() + self.winfo_height())
            self._dropdown_window.wm_geometry(f"{width}x{height}+{x}+{y}")

            self._dropdown_window.wm_deiconify()
        else:
            if self._dropdown_window is not None:
                self._dropdown_window.wm_withdraw()

        self._dropdown_open = state

    def filter_values(self, term: str) -> list[str]:
        term = term.lower()
        return [v for v in self.values if term in v.lower()]

a = AutoFillCombobox(root, [i['Song'] for i in tab.tab_info_all], entry_width=20, listbox_length=len(tab.tab_info_all))
a.pack()

tab.image_label.pack()
tab.text.pack()

def guess(tab_guess, attempts):
    attempts += 1
    if tab_guess.strip().lower() != tab.tab_info['Song'].lower():
        previous_text = tab.text.cget('text')
        if attempts == 1:
            try:
                tab.text.config(text=f'{previous_text} Guitar Tone: {tab.tab_info['Guitar Tone']}\n')
            except KeyError:
                tab.text.config(text=f'{previous_text} Guitar Tone: N/A\n')
        elif attempts == 2:
            try:
                tab.text.config(text=f'{previous_text} Lead/Rhythm: {tab.tab_info['Lead/Rhythm']}\n')
            except KeyError:
                tab.text.config(text=f'{previous_text} Lead/Rhythm: N/A\n')
        elif attempts == 3:
            try:
                tab.text.config(text=f'{previous_text} Guitar: {tab.tab_info['Guitar']}\n')
            except KeyError:
                tab.text.config(text=f'{previous_text} Guitar: N/A\n')
        elif attempts == 4:
            try:
                tab.text.config(text=f'{previous_text} Guitarist: {tab.tab_info['Guitarist']}\n')
            except KeyError:
                tab.text.config(text=f'{previous_text} Guitarist: N/A\n')
        elif attempts == 5:
            try:
                tab.text.config(text=f'{previous_text} Artist: {tab.tab_info['Artist']}\n')
            except KeyError:
                tab.text.config(text=f'{previous_text} Artist: N/A\n')
        elif attempts == 6:
            tab.image_label1.pack()
    else:
        previous_text = ''
        try:
            previous_text = f'{previous_text} Guitar Tone: {tab.tab_info['Guitar Tone']}\n'
        except KeyError:
            previous_text = f'{previous_text} Guitar Tone: N/A\n'
        try:
            previous_text = f'{previous_text} Lead/Rhythm: {tab.tab_info['Lead/Rhythm']}\n'
        except KeyError:
            previous_text = f'{previous_text} Lead/Rhythm: N/A\n'
        try:
            previous_text = f'{previous_text} Guitar: {tab.tab_info['Guitar']}\n'
        except KeyError:
            previous_text = f'{previous_text} Guitar: N/A\n'
        try:
            previous_text = f'{previous_text} Guitarist: {tab.tab_info['Guitarist']}\n'
        except KeyError:
            previous_text = f'{previous_text} Guitarist: N/A\n'
        try:
            previous_text = f'{previous_text} Artist: {tab.tab_info['Artist']}\n'
        except KeyError:
            previous_text = f'{previous_text} Artist: N/A\n'
        tab.image_label1.pack()
        tab.text.config(text=previous_text)
        tab.text1.config(text=f'Correct! Song: {tab.tab_info['Song']}\nAttempts: {attempts}')
        tab.text1.pack()
        attempts = 7
        tab.button.pack()
    return attempts


#for command line
'''
guess = input('Song: ').strip().lower()
while guess != tab_info['Song'].lower():
    attempts += 1
    if attempts == 1:
        try:
            print(f'Guitar Tone: {tab_info['Guitar Tone']}')
        except KeyError:
            print(f'Guitar Tone: N/A')
    elif attempts == 2:
        try:
            print(f'Lead/Rhythm: {tab_info['Lead/Rhythm']}')
        except KeyError:
            print(f'Lead/Rhythm: N/A')
    elif attempts == 3:
        try:
            print(f'Guitar: {tab_info['Guitar']}')
        except KeyError:
            print(f'Guitar: N/A')
    elif attempts == 4:
        try:
            print(f'Guitarist: {tab_info['Guitarist']}')
        except KeyError:
            print(f'Guitarist: N/A')
    elif attempts == 5:
        try:
            print(f'Artist: {tab_info['Artist']}')
        except KeyError:
            print(f'Artist: N/A')
    elif attempts == 6:
        imageStream = BytesIO(open(f'{os.getcwd()}/album_covers/{tab_index}.png', 'rb').read())
        image = Image.open(imageStream)
        image.show()
    guess = input('Song: ').strip().lower()
'''

if __name__ == "__main__":
    root.mainloop()