import tkinter as tk
import random
import time
import threading
import queue

import pyttsx3
import pythoncom


# ============== SETTINGS ==============

GAME_TIME = 30
WIN_SCORE = 10

GREEN = "#00FF41"
RED = "#FF3333"
WHITE = "#FFFFFF"
BLACK = "#050505"
YELLOW = "#FFFF00"

score = 0
answer = 0
game_running = False
question_end_time = 0
question_number = 0
key_count = 0
difficulty = "Easy"

speech_queue = queue.Queue()


# ============== VOICE SYSTEM ==============

def voice_worker():
    pythoncom.CoInitialize()

    try:
        engine = pyttsx3.init("sapi5")
        engine.setProperty("rate", 155)
        engine.setProperty("volume", 0.25)

        while True:
            msg = speech_queue.get()

            if msg is None:
                break

            try:
                engine.say(msg)
                engine.runAndWait()
            except Exception as error:
                print("Voice Error:", error)

    except Exception as error:
        print("Voice System Error:", error)

    finally:
        pythoncom.CoUninitialize()


threading.Thread(
    target=voice_worker,
    daemon=True
).start()


def speak(msg):
    speech_queue.put(msg)


# ============== MAIN WINDOW ==============

root = tk.Tk()
root.title("MATRIX - THE MATH CHALLENGE")
root.geometry("1000x700")
root.minsize(750, 600)
root.configure(bg=BLACK)


# ============== MATRIX BACKGROUND ==============

canvas = tk.Canvas(
    root,
    bg=BLACK,
    highlightthickness=0
)
canvas.place(x=0, y=0, relwidth=1, relheight=1)

drops = []


def create_drops():
    global drops

    columns = max(1, root.winfo_width() // 22)

    drops = [
        random.randint(-500, 0)
        for _ in range(columns)
    ]


def matrix_animation():
    canvas.delete("matrix")

    width = root.winfo_width()
    height = root.winfo_height()
    columns = max(1, width // 22)

    while len(drops) < columns:
        drops.append(random.randint(-300, 0))

    for i in range(columns):
        x = i * 22
        y = drops[i]

        letter = random.choice(
            "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        )

        canvas.create_text(
            x,
            y,
            text=letter,
            fill=GREEN,
            font=("Consolas", 12, "bold"),
            tags="matrix"
        )

        drops[i] += random.randint(8, 18)

        if drops[i] > height:
            drops[i] = random.randint(-300, 0)

    root.after(75, matrix_animation)


# ============== GAME PANEL ==============

panel = tk.Frame(
    root,
    bg=BLACK,
    highlightbackground=GREEN,
    highlightthickness=2
)

panel.place(
    relx=0.5,
    rely=0.5,
    anchor="center",
    width=700,
    height=570
)


def clear_panel():
    for widget in panel.winfo_children():
        widget.destroy()


# ============== START SCREEN ==============

def show_start_screen():

    global difficulty_var

    clear_panel()

    tk.Label(
        panel,
        text="M A T R I X",
        font=("Consolas", 38, "bold"),
        fg=GREEN,
        bg=BLACK
    ).pack(pady=(35, 8))

    tk.Label(
        panel,
        text="THE ULTIMATE MATH CHALLENGE",
        font=("Consolas", 13, "bold"),
        fg=WHITE,
        bg=BLACK
    ).pack(pady=5)

    tk.Label(
        panel,
        text="TOTAL QUESTIONS : 10",
        font=("Consolas", 19, "bold"),
        fg=GREEN,
        bg=BLACK
    ).pack(pady=(35, 15))

    tk.Label(
        panel,
        text="SELECT DIFFICULTY",
        font=("Consolas", 16, "bold"),
        fg=YELLOW,
        bg=BLACK
    ).pack(pady=8)

    difficulty_var = tk.StringVar(value=difficulty)

    menu = tk.OptionMenu(
        panel,
        difficulty_var,
        "Easy",
        "Medium",
        "Hard"
    )

    menu.config(
        font=("Consolas", 15, "bold"),
        bg=GREEN,
        fg=BLACK,
        width=12,
        activebackground=WHITE
    )
    menu.pack(pady=12)

    tk.Label(
        panel,
        text="30 SECONDS FOR EACH QUESTION",
        font=("Consolas", 13),
        fg=WHITE,
        bg=BLACK
    ).pack(pady=10)

    tk.Button(
        panel,
        text="START GAME",
        font=("Consolas", 18, "bold"),
        fg=BLACK,
        bg=GREEN,
        activebackground=WHITE,
        command=start_game,
        padx=25,
        pady=10,
        cursor="hand2"
    ).pack(pady=25)

    speak("Matrix system ready")


# ============== GAME SCREEN ==============

def show_game_screen():

    clear_panel()

    tk.Label(
        panel,
        text="M A T R I X",
        font=("Consolas", 34, "bold"),
        fg=GREEN,
        bg=BLACK
    ).pack(pady=(20, 5))

    global score_label, timer_label
    global question_label, entry, message

    info_frame = tk.Frame(panel, bg=BLACK)
    info_frame.pack(pady=15)

    score_label = tk.Label(
        info_frame,
        text="SCORE : 0 / 10",
        font=("Consolas", 21, "bold"),
        fg=GREEN,
        bg=BLACK
    )
    score_label.pack(pady=5)

    timer_label = tk.Label(
        info_frame,
        text="TIME : 30",
        font=("Consolas", 21, "bold"),
        fg=YELLOW,
        bg=BLACK
    )
    timer_label.pack(pady=5)

    question_label = tk.Label(
        panel,
        text="QUESTION",
        font=("Consolas", 29, "bold"),
        fg=WHITE,
        bg=BLACK
    )
    question_label.pack(pady=20)

    entry = tk.Entry(
        panel,
        font=("Consolas", 23),
        justify="center",
        width=12,
        bg="#111111",
        fg=GREEN,
        insertbackground=GREEN
    )
    entry.pack(pady=10)

    message = tk.Label(
        panel,
        text="SOLVE THE QUESTION",
        font=("Consolas", 14, "bold"),
        fg=GREEN,
        bg=BLACK
    )
    message.pack(pady=12)

    entry.bind("<Return>", check_answer)
    entry.bind("<KeyPress>", keyboard_feedback)


# ============== QUESTION GENERATOR ==============

def new_question():

    global answer
    global question_end_time
    global question_number

    if not game_running:
        return

    question_number += 1

    if difficulty == "Easy":
        low, high = 2, 20

    elif difficulty == "Medium":
        low, high = 10, 50

    else:
        low, high = 20, 100

    a = random.randint(low, high)
    b = random.randint(2, max(3, high // 2))

    operation = random.choice(["+", "-", "*", "/"])

    if operation == "+":
        answer = a + b

    elif operation == "-":
        if a < b:
            a, b = b, a
        answer = a - b

    elif operation == "*":
        answer = a * b

    else:
        answer = random.randint(2, 15)
        b = random.randint(2, 15)
        a = answer * b

    question_label.config(
        text=f"{a} {operation} {b} = ?"
    )

    entry.delete(0, tk.END)
    entry.focus_set()

    question_end_time = time.perf_counter() + GAME_TIME

    timer_label.config(
        text="TIME : 30",
        fg=YELLOW
    )

    message.config(
        text=f"QUESTION {question_number} / 10",
        fg=GREEN
    )

    speak(f"Question {question_number}. What is {a} {operation} {b}?")


# ============== KEYBOARD VOICE ==============

def keyboard_feedback(event):

    global key_count

    if not game_running:
        return

    if event.keysym in (
        "Return", "Shift_L", "Shift_R",
        "Control_L", "Control_R",
        "Alt_L", "Alt_R", "Tab"
    ):
        return

    key_count += 1

    if key_count >= 8:
        key_count = 0
        speak("Keep going")


# ============== CHECK ANSWER ==============

def check_answer(event=None):

    global score

    if not game_running:
        return

    try:
        user_answer = int(entry.get())

    except ValueError:
        message.config(
            text="ENTER A VALID NUMBER",
            fg=RED
        )
        return

    if user_answer == answer:

        score += 1

        score_label.config(
            text=f"SCORE : {score} / 10"
        )

        speak("Correct answer")

        if score >= WIN_SCORE:
            end_game(True)
            return

        new_question()

    else:

        message.config(
            text="WRONG ANSWER! TRY AGAIN",
            fg=RED
        )

        speak("Try again")

        entry.delete(0, tk.END)
        entry.focus_set()


# ============== TIMER ==============

def update_timer():

    if not game_running:
        return

    remaining = question_end_time - time.perf_counter()

    if remaining <= 0:
        timer_label.config(
            text="TIME : 0",
            fg=RED
        )

        end_game(False)
        return

    seconds = int(remaining + 0.999)

    timer_label.config(
        text=f"TIME : {seconds}"
    )

    if seconds <= 10:
        timer_label.config(fg=RED)

    root.after(100, update_timer)


# ============== START GAME ==============

def start_game():

    global score
    global game_running
    global question_number
    global key_count
    global difficulty

    if game_running:
        return

    difficulty = difficulty_var.get()

    score = 0
    question_number = 0
    key_count = 0
    game_running = True

    show_game_screen()

    speak(
        f"Game started. Difficulty {difficulty}. "
        "You need ten correct answers to win."
    )

    new_question()
    update_timer()


# ============== END GAME ==============

def end_game(won):

    global game_running

    if not game_running:
        return

    game_running = False

    clear_panel()

    if won:

        if difficulty == "Easy":
            rank = "B - ROOKIE"

        elif difficulty == "Medium":
            rank = "A - ELITE"

        else:
            rank = "S - LEGEND"

        result = "YOU WIN!"
        color = GREEN

        speak(f"Congratulations. You win. Your rank is {rank}")

    else:

        result = "YOU LOSE!"
        rank = "NO RANK"
        color = RED

        speak("Game over. You missed a question. Try again.")

    tk.Label(
        panel,
        text=result,
        font=("Consolas", 38, "bold"),
        fg=color,
        bg=BLACK
    ).pack(pady=(45, 15))

    tk.Label(
        panel,
        text=f"SCORE : {score} / 10",
        font=("Consolas", 23, "bold"),
        fg=WHITE,
        bg=BLACK
    ).pack(pady=10)

    tk.Label(
        panel,
        text=f"RANK : {rank}",
        font=("Consolas", 23, "bold"),
        fg=YELLOW if won else RED,
        bg=BLACK
    ).pack(pady=15)

    tk.Label(
        panel,
        text=f"DIFFICULTY : {difficulty}",
        font=("Consolas", 15),
        fg=GREEN,
        bg=BLACK
    ).pack(pady=8)

    tk.Button(
        panel,
        text="RESTART GAME",
        font=("Consolas", 18, "bold"),
        fg=BLACK,
        bg=GREEN,
        activebackground=WHITE,
        command=show_start_screen,
        padx=25,
        pady=10,
        cursor="hand2"
    ).pack(pady=25)


# ============== RUN ==============

create_drops()
matrix_animation()
show_start_screen()

root.mainloop()
