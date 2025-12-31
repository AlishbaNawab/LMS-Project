from tkinter import *
from tkinter import ttk, messagebox, simpledialog
from PIL import Image, ImageTk
from app import LibrarySystem

lms = LibrarySystem()
current_member_id = None
current_member_name = None

root = Tk()
root.title("Library Management System")
root.geometry("1200x700")
root.resizable(True, True)

bg_image = Image.open("background.jpg").resize((1200, 700))
bg_photo = ImageTk.PhotoImage(bg_image)

container = Frame(root)
container.pack(fill="both", expand=True)
frames = {}
msg = StringVar()

def show(name):
    frames[name].tkraise()
    msg.set("")

class BackgroundFrame(Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.original_bg = Image.open("background.jpg")  # original image
        self.bg_photo = ImageTk.PhotoImage(self.original_bg)
        self.bg_label = Label(self, image=self.bg_photo)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Bind resize event
        self.bind("<Configure>", self.resize_bg)

    def resize_bg(self, event):
        # Resize image to current frame size
        new_img = self.original_bg.resize((event.width, event.height))
        self.bg_photo = ImageTk.PhotoImage(new_img)
        self.bg_label.config(image=self.bg_photo)

# LOGIN
class Login(BackgroundFrame):
    def __init__(self):
        super().__init__(container)
        Label(self, text="Login", font=("Arial", 30, "bold"), bg="#000000", fg="white").pack(pady=50)
        btn_frame = Frame(self, bg="#000000")
        btn_frame.pack()
        Button(btn_frame, text="Librarian", width=25, font=("Arial", 14),
               command=lambda: show("Librarian")).pack(pady=10)
        Button(btn_frame, text="Member", width=25, font=("Arial", 14),
               command=self.member_login).pack(pady=10)

    def member_login(self):
        global current_member_id, current_member_name
        uid = simpledialog.askstring("Member Login", "Enter Member ID")
        if not uid:
            return
        uid = str(uid).upper()
        m = lms.get_member(uid)
        if not m:
            messagebox.showerror("Error", "Invalid Member ID")
            return
        current_member_id = uid
        current_member_name = m.name
        messagebox.showinfo("Welcome", f"Welcome {m.name}")
        show("Member")

# LIBRARIAN
class Librarian(BackgroundFrame):
    def __init__(self):
        super().__init__(container)
        Label(self, text="Librarian Panel", font=("Arial", 24, "bold"), bg="#000000", fg="white").pack(pady=20)
        btn_frame = Frame(self, bg="#000000")
        btn_frame.pack(pady=10)
        Button(btn_frame, text="Books Management", width=25, font=("Arial", 12),
               command=lambda: (frames["Books"].load(False), show("Books"))).grid(row=0, column=0, pady=5, padx=10)
        Button(btn_frame, text="Issue Requests", width=25, font=("Arial", 12),
               command=lambda: (frames["IssueRequests"].load(), show("IssueRequests"))).grid(row=1, column=0, pady=5, padx=10)
        Button(btn_frame, text="Return Requests", width=25, font=("Arial", 12),
               command=lambda: (frames["ReturnRequests"].load(), show("ReturnRequests"))).grid(row=2, column=0, pady=5, padx=10)
        Button(btn_frame, text="Members Management", width=25, font=("Arial", 12),
               command=lambda: (frames["Members"].load(), show("Members"))).grid(row=3, column=0, pady=5, padx=10)
        Button(btn_frame, text="Logout", width=25, font=("Arial", 12, "bold"), bg="red", fg="white",
               command=lambda: show("Login")).grid(row=4, column=0, pady=20)

# MEMBER
class Member(BackgroundFrame):
    def __init__(self):
        super().__init__(container)
        self.lbl = Label(self, font=("Arial", 22, "bold"), bg="#000000", fg="white")
        self.lbl.pack(pady=20)
        btn_frame = Frame(self, bg="#000000")
        btn_frame.pack(pady=10)
        Button(btn_frame, text="View / Search Books", width=25, font=("Arial", 12),
               command=lambda: (frames["Books"].load(True), show("Books"))).pack(pady=5)
        Button(btn_frame, text="My Requests / Records", width=25, font=("Arial", 12),
               command=lambda: (frames["MyTransactions"].load(), show("MyTransactions"))).pack(pady=5)
        Button(btn_frame, text="Logout", width=25, font=("Arial", 12, "bold"), bg="red", fg="white",
               command=lambda: show("Login")).pack(pady=20)

    def tkraise(self):
        self.lbl.config(text=f"Member Panel – {current_member_name}")
        super().tkraise()

# BOOKS
class Books(BackgroundFrame):
    def __init__(self):
        super().__init__(container)
        Label(self, text="Books", font=("Arial", 22, "bold"), bg="#000000", fg="white").pack(pady=10)

        cols = ("ID", "Title", "Author", "Genre", "Qty", "Avail")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=18)
        style = ttk.Style()
        style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", foreground="black")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120, anchor=CENTER)
        self.tree.pack(fill="both", expand=True, padx=20)

        self.btn_frame = Frame(self, bg="#000000")
        self.btn_frame.pack(pady=10)
        Button(self.btn_frame, text="Add Book", width=15, command=self.add_book).grid(row=0, column=0, padx=5)
        Button(self.btn_frame, text="Update Selected", width=15, command=self.update_book).grid(row=0, column=1, padx=5)
        Button(self.btn_frame, text="Remove Selected", width=15, command=self.remove_book).grid(row=0, column=2, padx=5)

        Button(self, text="Back", width=20, command=self.go_back).pack(pady=10)

        self.is_member = False
        self.selected = None
        self.tree.bind("<ButtonRelease-1>", self.select)

    def load(self, member):
        self.is_member = member
        self.tree.delete(*self.tree.get_children())
        for b in lms.books.values():
            self.tree.insert("", END, values=(b.id, b.title, b.author, b.genre, b.qty, b.avail))
        if member:
            self.btn_frame.pack_forget()
        else:
            self.btn_frame.pack(pady=10)

    def select(self, e):
        sel = self.tree.focus()
        if sel:
            self.selected = self.tree.item(sel)["values"]
            if self.is_member:
                qty = simpledialog.askinteger("Quantity", "Enter quantity to request", minvalue=1, maxvalue=self.selected[5])
                if qty:
                    if messagebox.askyesno("Issue Book", f"Request '{self.selected[1]}' x {qty}?"):
                        try:
                            for _ in range(qty):
                                lms.request_issue(current_member_id, self.selected[0])
                            messagebox.showinfo("Success", "Issue request sent")
                        except Exception as ex:
                            messagebox.showerror("Error", str(ex))

    def add_book(self):
        self.book_form()

    def update_book(self):
        if not self.selected:
            return
        self.book_form(self.selected)

    def book_form(self, data=None):
        win = Toplevel(self)
        win.title("Book Form")
        labels = ["Book ID", "Title", "Author", "Genre", "Quantity"]
        entries = {}
        for i, l in enumerate(labels):
            Label(win, text=l).grid(row=i, column=0, padx=10, pady=5)
            e = Entry(win)
            e.grid(row=i, column=1)
            if data:
                e.insert(0, data[i])
                if l == "Book ID":
                    e.config(state="disabled")
            entries[l] = e

        def save():
            bid = entries["Book ID"].get()
            title = entries["Title"].get()
            author = entries["Author"].get()
            genre = entries["Genre"].get()
            qty = int(entries["Quantity"].get())
            if data:
                b = lms.books[bid]
                diff = qty - b.qty
                b.title = title; b.author = author; b.genre = genre
                b.qty = qty; b.avail += diff
                lms.save_books()
                msg.set("Book updated")
            else:
                msg.set(lms.add_book(bid, title, author, genre, qty))
            self.load(self.is_member)
            win.destroy()

        Button(win, text="Save", width=15, command=save).grid(row=6, columnspan=2, pady=10)

    def remove_book(self):
        if self.selected:
            msg.set(lms.remove_book(self.selected[0]))
            self.load(self.is_member)

    def go_back(self):
        show("Member" if self.is_member else "Librarian")

# MEMBERS 
class Members(BackgroundFrame):
    def __init__(self):
        super().__init__(container)
        Label(self, text="Members", font=("Arial", 22, "bold"), bg="#000000", fg="white").pack(pady=10)
        cols = ("ID", "Name", "Department", "Contact")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        style = ttk.Style()
        style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", foreground="black")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=150, anchor=CENTER)
        self.tree.pack(fill="both", expand=True, padx=20)

        btn_frame = Frame(self, bg="#000000")
        btn_frame.pack(pady=10)
        Button(btn_frame, text="Add Member", width=15, command=self.add_member).grid(row=0, column=0, padx=5)
        Button(btn_frame, text="Update Selected", width=15, command=self.update_member).grid(row=0, column=1, padx=5)
        Button(btn_frame, text="Remove Selected", width=15, command=self.remove_member).grid(row=0, column=2, padx=5)
        Button(btn_frame, text="Back", width=15, command=lambda: show("Librarian")).grid(row=0, column=3, padx=5)

        self.selected = None
        self.tree.bind("<ButtonRelease-1>", self.select)

    def load(self):
        self.tree.delete(*self.tree.get_children())
        for m in lms.members.values():
            self.tree.insert("", END, values=(m.id, m.name, m.department, m.contact))

    def select(self, e):
        sel = self.tree.focus()
        if sel:
            self.selected = self.tree.item(sel)["values"]

    def add_member(self):
        win = Toplevel(self)
        fields = ["UserID", "Name", "Department", "Contact"]
        ent = {}
        for i, f in enumerate(fields):
            Label(win, text=f).grid(row=i, column=0)
            e = Entry(win)
            e.grid(row=i, column=1)
            ent[f] = e
        def save():
            msg.set(lms.add_member({k: ent[k].get() for k in ent}))
            self.load()
            win.destroy()
        Button(win, text="Save", command=save).grid(row=5, columnspan=2, pady=5)

    def update_member(self):
        if not self.selected:
            return
        win = Toplevel(self)
        fields = ["Name", "Department", "Contact"]
        ent = {}
        for i, f in enumerate(fields):
            Label(win, text=f).grid(row=i, column=0)
            e = Entry(win)
            e.grid(row=i, column=1)
            e.insert(0, self.selected[i+1])
            ent[f] = e
        def save():
            msg.set(lms.update_member(self.selected[0],
                                      ent["Name"].get(),
                                      ent["Department"].get(),
                                      ent["Contact"].get()))
            self.load()
            win.destroy()
        Button(win, text="Save", command=save).grid(row=4, columnspan=2, pady=5)

    def remove_member(self):
        if self.selected:
            msg.set(lms.remove_member(self.selected[0]))
            self.load()

# TRANSACTIONS 
class IssueRequests(BackgroundFrame):
    def __init__(self):
        super().__init__(container)
        Label(self, text="Issue Requests", font=("Arial", 22, "bold"), bg="#000000", fg="white").pack(pady=10)
        self.tree = ttk.Treeview(self, columns=("TID","Member","Book","Qty","Status"), show="headings")
        style = ttk.Style()
        style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", foreground="black")
        for c in ("TID","Member","Book","Qty","Status"):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120, anchor=CENTER)
        self.tree.pack(fill="both", expand=True, padx=20)
        btn_frame = Frame(self, bg="#000000")
        btn_frame.pack(pady=10)
        Button(btn_frame, text="Approve", width=15, command=self.approve).grid(row=0, column=0, padx=5)
        Button(btn_frame, text="Decline", width=15, command=self.decline).grid(row=0, column=1, padx=5)
        Button(btn_frame, text="Back", width=15, command=lambda: show("Librarian")).grid(row=0, column=2, padx=5)

    def load(self):
        self.tree.delete(*self.tree.get_children())
        for t in lms.transactions:
            if t.status=="REQUESTED":
                self.tree.insert("", END, values=(t.id,t.uid,t.bid,t.qty,t.status))

    def approve(self):
        sel = self.tree.focus()
        if sel:
            tid = self.tree.item(sel)["values"][0]
            lms.approve_issue(tid, approve=True)
            self.load()

    def decline(self):
        sel = self.tree.focus()
        if sel:
            tid = self.tree.item(sel)["values"][0]
            reason = simpledialog.askstring("Reason", "Enter reason for decline")
            lms.approve_issue(tid, approve=False, reason=reason)
            self.load()

class ReturnRequests(BackgroundFrame):
    def __init__(self):
        super().__init__(container)
        Label(self, text="Return Requests", font=("Arial", 22, "bold"), bg="#000000", fg="white").pack(pady=10)
        self.tree = ttk.Treeview(self, columns=("TID","Member","Book","Qty","Status","DueDate"), show="headings")
        style = ttk.Style()
        style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", foreground="black")
        for c in ("TID","Member","Book","Qty","Status","DueDate"):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120, anchor=CENTER)
        self.tree.pack(fill="both", expand=True, padx=20)
        btn_frame = Frame(self, bg="#000000")
        btn_frame.pack(pady=10)
        Button(btn_frame, text="Approve", width=15, command=self.approve).grid(row=0, column=0, padx=5)
        Button(btn_frame, text="Decline", width=15, command=self.decline).grid(row=0, column=1, padx=5)
        Button(btn_frame, text="Back", width=15, command=lambda: show("Librarian")).grid(row=0, column=2, padx=5)

    def load(self):
        self.tree.delete(*self.tree.get_children())
        for t in lms.transactions:
            if t.status=="RETURN_REQUESTED":
                self.tree.insert("", END, values=(t.id,t.uid,t.bid,t.qty,t.status,t.due_date))

    def approve(self):
        sel = self.tree.focus()
        if sel:
            tid = self.tree.item(sel)["values"][0]
            lms.approve_return(tid, approve=True)
            self.load()

    def decline(self):
        sel = self.tree.focus()
        if sel:
            tid = self.tree.item(sel)["values"][0]
            reason = simpledialog.askstring("Reason", "Enter reason for decline")
            lms.approve_return(tid, approve=False, reason=reason)
            self.load()

class MyTransactions(BackgroundFrame):
    def __init__(self):
        super().__init__(container)
        Label(self, text="My Records", font=("Arial", 22, "bold"), bg="#000000", fg="white").pack(pady=10)
        self.tree = ttk.Treeview(self, columns=("Book","Qty","Status","Fine","Reason","DueDate"), show="headings")
        style = ttk.Style()
        style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", foreground="black")
        for c in ("Book","Qty","Status","Fine","Reason","DueDate"):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120, anchor=CENTER)
        self.tree.pack(fill="both", expand=True, padx=20)
        btn_frame = Frame(self, bg="#000000")
        btn_frame.pack(pady=10)
        Button(btn_frame, text="Return Selected Book", width=25, command=self.return_book).grid(row=0, column=0, padx=5)
        Button(btn_frame, text="Back", width=25, command=lambda: show("Member")).grid(row=0, column=1, padx=5)

    def load(self):
        self.tree.delete(*self.tree.get_children())
        for t in lms.transactions:
            if t.uid==current_member_id:
                self.tree.insert("", END, values=(t.bid,t.qty,t.status,t.fine,t.reason,t.due_date))

    def return_book(self):
        sel = self.tree.focus()
        if sel:
            bid = self.tree.item(sel)["values"][0]
            try:
                lms.request_return(current_member_id, bid)
                messagebox.showinfo("Requested", "Return request sent to librarian")
                self.load()
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

# REGISTER FRAMES
frames["Login"] = Login()
frames["Librarian"] = Librarian()
frames["Member"] = Member()
frames["Books"] = Books()
frames["Members"] = Members()
frames["IssueRequests"] = IssueRequests()
frames["ReturnRequests"] = ReturnRequests()
frames["MyTransactions"] = MyTransactions()

for f in frames.values():
    f.place(relwidth=1, relheight=1)

Label(root, textvariable=msg, fg="green", font=("Arial", 12, "bold")).pack(side=BOTTOM, pady=5)
show("Login")
root.mainloop()
