import sys
import os
import csv
import tempfile
import shutil
import unittest

# project root ko path me add karo
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import app

class TestLibrarySystem(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()

        # Test CSV paths
        app.DATA_PATH = self.temp_dir + "\\"
        app.BOOKS_FILE = os.path.join(self.temp_dir, "books.csv")
        app.USERS_FILE = os.path.join(self.temp_dir, "users.csv")
        app.TRANS_FILE = os.path.join(self.temp_dir, "transactions.csv")

        # Empty test CSV files
        with open(app.BOOKS_FILE, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(
                ["BookID","Title","Author","Genre","Quantity","Available"]
            )

        with open(app.USERS_FILE, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(
                ["UserID","Name","Department","Contact"]
            )

        with open(app.TRANS_FILE, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(
                ["TransactionID","UserID","BookID","IssueDate",
                 "ReturnDate","Status","Fine","Quantity","Reason","DueDate"]
            )

        # Library system with TEMP data
        self.lib = app.LibrarySystem()

        def tearDown(self):
            try:
                shutil.rmtree(self.temp_dir)
            except PermissionError:
                pass


    # UNIT TESTS

    def test_add_book(self):
        msg = self.lib.add_book("B1", "Python", "Guido", "Programming", 2)
        self.assertEqual(msg, "Book added successfully")
        self.assertIn("B1", self.lib.books)

    def test_add_member(self):
        data = {
            "UserID": "M1",
            "Name": "Ali",
            "Department": "CS",
            "Contact": "123"
        }
        msg = self.lib.add_member(data)
        self.assertEqual(msg, "Member added successfully")
        self.assertIn("M1", self.lib.members)

    def test_issue_book(self):
        self.lib.add_book("B1", "Python", "Guido", "Programming", 1)
        self.lib.add_member({"UserID": "M1", "Name": "Ali"})

        self.lib.request_issue("M1", "B1")
        self.assertEqual(self.lib.transactions[0].status, "REQUESTED")

    def test_return_book(self):
        self.lib.add_book("B1", "Python", "Guido", "Programming", 1)
        self.lib.add_member({"UserID": "M1", "Name": "Ali"})

        self.lib.request_issue("M1", "B1")
        tid = self.lib.transactions[0].id
        self.lib.approve_issue(tid, True)

        self.lib.request_return("M1", "B1")
        self.lib.approve_return(tid, True)

        self.assertEqual(self.lib.transactions[0].status, "RETURNED")


if __name__ == "__main__":
    unittest.main()
