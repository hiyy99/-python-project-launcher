# --- IMPORTS ---
# --- GLOBALS ---
def on_enter(e):
    e.widget.configure(bg="#444")  # цвет при наведении

def on_leave(e):
    e.widget.configure(bg=THEMES[current_theme]["button_bg"])  # возвращаем исходный
btn = tk.Button(btn_frame, text="📘 Сгенерировать README", command=generate_readme,
                bg=THEMES[current_theme]["button_bg"], fg=THEMES[current_theme]["button_fg"])
btn.pack(side="left", padx=5)
btn.bind("<Enter>", on_enter)  # навёл мышь
btn.bind("<Leave>", on_leave)  # убрал мышь
# --- FUNCTIONS ---
# --- HANDLERS ---
# --- MAIN ---
if __name__ == "__main__":
    print("✅ Шаблон бота готов. Вставь сюда код.")
