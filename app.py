# app.py
import csv
import threading
from datetime import datetime, timedelta
from collections import OrderedDict

DATA_PATH = "data/"
BOOKS_FILE = DATA_PATH + "books.csv"
USERS_FILE = DATA_PATH + "users.csv"
TRANS_FILE = DATA_PATH + "transactions.csv"

MAX_BOOKS_PER_MEMBER = 3
FINE_PER_DAY = 100
ISSUE_DAYS = 14     # days before fine applies

# ADT
class Book:
    def __init__(self, bid, title, author, genre, qty, avail):
        self.id = str(bid)
        self.title = title
        self.author = author
        self.genre = genre
        self.qty = int(qty)
        self.avail = int(avail)

class Member:
    def __init__(self, uid, name, department, contact):
        self.id = str(uid)
        self.name = name
        self.department = department
        self.contact = contact

class Transaction:
    def __init__(self, tid, uid, bid, issue_date="", return_date="", status="REQUESTED", fine=0, qty=1):
        self.id = str(tid)
        self.uid = str(uid)
        self.bid = str(bid)
        self.issue_date = issue_date
        self.return_date = return_date
        self.status = status
        self.fine = float(fine)
        self.qty = int(qty)
        self.reason = ""
        self.due_date = ""

# CORE
class LibrarySystem:
    def __init__(self):
        self.books = OrderedDict()
        self.members = OrderedDict()
        self.transactions = []
        self.lock = threading.Lock()
        self.load_books()
        self.load_members()
        self.load_transactions()

    def get_member(self, uid):
        return self.members.get(str(uid).upper())

    # LOAD
    def load_books(self):
        try:
            with open(BOOKS_FILE, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    bid = str(row["BookID"]).strip().upper()
                    if bid in self.books:
                        b = self.books[bid]
                        b.qty += int(row["Quantity"])
                        b.avail += int(row["Available"])
                    else:
                        self.books[bid] = Book(
                            bid,row["Title"],row["Author"],row["Genre"],
                            row["Quantity"],row["Available"]
                        )
        except FileNotFoundError:
            pass

    def load_members(self):
        try:
            with open(USERS_FILE, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    uid = str(row["UserID"]).strip().upper()
                    self.members[uid] = Member(
                        uid,row["Name"],row.get("Department",""),row.get("Contact","")
                    )
        except FileNotFoundError:
            pass

    def load_transactions(self):
        try:
            with open(TRANS_FILE, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    t = Transaction(
                        row["TransactionID"], row["UserID"], row["BookID"],
                        row.get("IssueDate",""), row.get("ReturnDate",""),
                        row.get("Status","REQUESTED"),
                        float(row.get("Fine",0)),
                        int(row.get("Quantity",1))
                    )
                    t.reason = row.get("Reason","")
                    t.due_date = row.get("DueDate","")
                    self.transactions.append(t)
        except FileNotFoundError:
            pass

    # SAVE
    def save_books(self):
        def _save():
            with self.lock:
                with open(BOOKS_FILE,"w",newline="",encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow(["BookID","Title","Author","Genre","Quantity","Available"])
                    for b in self.books.values():
                        writer.writerow([b.id,b.title,b.author,b.genre,b.qty,b.avail])
        threading.Thread(target=_save).start()

    def save_members(self):
        def _save():
            with self.lock:
                with open(USERS_FILE,"w",newline="",encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow(["UserID","Name","Department","Contact"])
                    for m in self.members.values():
                        writer.writerow([m.id,m.name,m.department,m.contact])
        threading.Thread(target=_save).start()

    def save_transactions(self):
        def _save():
            with self.lock:
                with open(TRANS_FILE,"w",newline="",encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow(["TransactionID","UserID","BookID","IssueDate","ReturnDate","Status","Fine","Quantity","Reason","DueDate"])
                    for t in self.transactions:
                        writer.writerow([t.id,t.uid,t.bid,t.issue_date,t.return_date,t.status,t.fine,t.qty,t.reason,t.due_date])
        threading.Thread(target=_save).start()

    # BOOK MANAGEMENT
    def add_book(self,bid,title,author,genre,qty):
        bid = str(bid).upper()
        if bid in self.books:
            b = self.books[bid]
            b.qty += int(qty)
            b.avail += int(qty)
            self.save_books()
            return "Book exists – quantity increased"
        else:
            self.books[bid] = Book(bid,title,author,genre,qty,qty)
            self.save_books()
            return "Book added successfully"

    def remove_book(self,bid):
        bid = str(bid).upper()
        if bid in self.books:
            del self.books[bid]
            self.save_books()
            return "Book removed"
        return "Book not found"

    # MEMBER MANAGEMENT
    def add_member(self,data):
        uid = str(data["UserID"]).upper()
        if uid in self.members:
            return "Member already exists"
        self.members[uid] = Member(uid,data["Name"],data.get("Department",""),data.get("Contact",""))
        self.save_members()
        return "Member added successfully"

    def remove_member(self,uid):
        uid = str(uid).upper()
        if uid in self.members:
            del self.members[uid]
            self.save_members()
            return "Member removed"
        return "Member not found"

    def update_member(self,uid,name,department,contact):
        uid = str(uid).upper()
        if uid in self.members:
            m = self.members[uid]
            m.name = name
            m.department = department
            m.contact = contact
            self.save_members()
            return "Member updated"
        return "Member not found"

    # ISSUE/RETURN
    def request_issue(self,uid,bid):
        uid = str(uid).upper()
        bid = str(bid).upper()
        if uid not in self.members:
            raise Exception("Invalid member")
        if bid not in self.books:
            raise Exception("Book not found")
        issued = [t for t in self.transactions if t.uid==uid and t.status=="ISSUED"]
        if len(issued) >= MAX_BOOKS_PER_MEMBER:
            raise Exception("Issue limit reached")
        b = self.books[bid]
        if b.avail <= 0:
            raise Exception("Book not available")
        t = Transaction(str(datetime.now().timestamp()),uid,bid,"","","REQUESTED",qty=1)
        self.transactions.append(t)
        self.save_transactions()

    def request_return(self,uid,bid):
        uid = str(uid).upper()
        bid = str(bid).upper()
        for t in self.transactions:
            if t.uid==uid and t.bid==bid and t.status=="ISSUED":
                t.status="RETURN_REQUESTED"
                self.save_transactions()
                return
        raise Exception("No issued book found")

    def approve_issue(self,tid,approve=True,reason=""):
        t = next((x for x in self.transactions if x.id==tid), None)
        if not t:
            return
        b = self.books.get(t.bid)
        if approve:
            if b and b.avail>0:
                b.avail -= 1
                t.status = "ISSUED"
                t.issue_date = datetime.now().strftime("%Y-%m-%d")
                t.due_date = (datetime.now() + timedelta(days=ISSUE_DAYS)).strftime("%Y-%m-%d")
                self.save_books()
            else:
                t.status="DECLINED"
                t.reason="Book not available"
        else:
            t.status="DECLINED"
            t.reason=reason
        self.save_transactions()

    def approve_return(self,tid,approve=True,reason=""):
        t = next((x for x in self.transactions if x.id==tid), None)
        if not t:
            return
        b = self.books.get(t.bid)
        if approve:
            if b:
                b.avail += 1
                t.status="RETURNED"
                t.return_date=datetime.now().strftime("%Y-%m-%d")
                due = datetime.strptime(t.due_date,"%Y-%m-%d")
                days = (datetime.now()-due).days
                t.fine = FINE_PER_DAY*days if days>0 else 0
                self.save_books()
        else:
            t.status="DECLINED"
            t.reason=reason
        self.save_transactions()
