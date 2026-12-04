
import csv
import os
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from collections import defaultdict


class InsufficientBalanceError(Exception):
    pass

FILE_NAME = "transactions.csv"


def save_transaction(account, transaction_type, amount, balance):

    file_exists = os.path.exists(FILE_NAME)

    with open(FILE_NAME, "a", newline="") as file:

        writer = csv.writer(file)

        if not file_exists or os.path.getsize(FILE_NAME) == 0:
            writer.writerow([
                "Date", "Account", "Type", "Amount", "Balance"
            ])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            account,
            transaction_type,
            amount,
            balance
        ])


def read_transactions():

    records = []

    try:
        with open(FILE_NAME, "r") as file:

            reader = csv.DictReader(file)

            for row in reader:
                row["Amount"] = float(row["Amount"])
                row["Balance"] = float(row["Balance"])
                records.append(row)

    except FileNotFoundError:
        print("No transaction history found.")

    return records


# =====================================
# BASE ACCOUNT CLASS
# =====================================

class Account:

    def __init__(self, holder, balance=0):

        self.holder = holder
        self.balance = balance

    def deposit(self, amount):

        if amount <= 0:
            raise ValueError("Amount must be positive.")

        self.balance += amount

        save_transaction(
            self.__class__.__name__,
            "Deposit",
            amount,
            self.balance
        )

        print("Deposit successful!")

    def withdraw(self, amount):

        if amount <= 0:
            raise ValueError("Amount must be positive.")

        if amount > self.balance:
            raise InsufficientBalanceError(
                "Insufficient balance!"
            )

        self.balance -= amount

        save_transaction(
            self.__class__.__name__,
            "Withdrawal",
            amount,
            self.balance
        )

        print("Withdrawal successful!")

    def show_balance(self):

        print("\nAccount Holder:", self.holder)
        print("Account Type:", self.__class__.__name__)
        print("Available Balance: Rs.", self.balance)



###### SAVINGS ACCOUNT


class SavingsAccount(Account):

    INTEREST_RATE = 0.04

    def add_interest(self):

        interest = self.balance * self.INTEREST_RATE

        self.balance += interest

        save_transaction(
            self.__class__.__name__,
            "Interest",
            interest,
            self.balance
        )

        print("Interest added: Rs.", round(interest, 2))



############### CURRENT ACCOUNT


class CurrentAccount(Account):

    OVERDRAFT_LIMIT = 5000

    def withdraw(self, amount):

        if amount <= 0:
            raise ValueError("Amount must be positive.")

        if self.balance - amount < -self.OVERDRAFT_LIMIT:
            raise InsufficientBalanceError(
                "Overdraft limit exceeded!"
            )

        self.balance -= amount

        save_transaction(
            self.__class__.__name__,
            "Withdrawal",
            amount,
            self.balance
        )

        print("Withdrawal successful!")



############ BALANCE OVER TIME CHART
def balance_chart():

    records = read_transactions()

    if not records:
        print("No data available.")
        return

    dates = [r["Date"] for r in records]
    balances = [r["Balance"] for r in records]

    plt.figure(figsize=(10, 5))

    plt.plot(dates, balances, marker="o")

    plt.title("Bank Balance Over Time")
    plt.xlabel("Transaction Date")
    plt.ylabel("Balance (Rs.)")

    plt.xticks(rotation=45)
    plt.grid(True)
    plt.tight_layout()
    plt.show()

# MONTHLY DEPOSIT VS WITHDRAWAL CHART
def monthly_chart():

    records = read_transactions()

    if not records:
        print("No data available.")
        return

    monthly = defaultdict(lambda: [0, 0])

    for r in records:

        month = r["Date"][:7]

        if r["Type"] in ["Deposit", "Interest"]:
            monthly[month][0] += r["Amount"]

        elif r["Type"] == "Withdrawal":
            monthly[month][1] += r["Amount"]

    months = sorted(monthly.keys())

    deposits = [monthly[m][0] for m in months]
    withdrawals = [monthly[m][1] for m in months]

    x = np.arange(len(months))
    width = 0.35

    plt.figure(figsize=(9, 5))

    plt.bar(x - width/2, deposits, width, label="Deposits")
    plt.bar(x + width/2, withdrawals, width, label="Withdrawals")

    plt.xticks(x, months, rotation=45)

    plt.xlabel("Month")
    plt.ylabel("Amount (Rs.)")
    plt.title("Monthly Deposits vs Withdrawals")

    plt.legend()
    plt.tight_layout()
    plt.show()

# NUMPY OUTLIER DETECTION
def detect_outliers():

    records = read_transactions()

    if len(records) < 2:
        print("Not enough transaction data.")
        return

    amounts = np.array([r["Amount"] for r in records])

    mean = np.mean(amounts)
    std = np.std(amounts)

    print("\nMean:", round(mean, 2))
    print("Standard Deviation:", round(std, 2))

    if std == 0:
        print("No unusual transactions detected.")
        return

    found = False

    for r in records:

        z_score = abs((r["Amount"] - mean) / std)

        if z_score > 2:

            print("\nUnusual Transaction Found!")
            print("Date:", r["Date"])
            print("Type:", r["Type"])
            print("Amount:", r["Amount"])
            print("Z-score:", round(z_score, 2))

            found = True

    if not found:
        print("No unusual transactions detected.")

# MAIN PROGRAM
print("======================================")
print("       BANK ACCOUNT SIMULATOR")
print("======================================")

holder = input("Enter Account Holder Name: ")

print("\nSelect Account Type:")
print("1. Savings Account")
print("2. Current Account")

choice = input("Enter choice: ")

try:

    initial_balance = float(
        input("Enter Opening Balance: ")
    )

    if initial_balance < 0:
        raise ValueError("Opening balance cannot be negative.")

    if choice == "1":

        account = SavingsAccount(holder, initial_balance)

    elif choice == "2":

        account = CurrentAccount(holder, initial_balance)

    else:

        print("Invalid account type!")
        exit()

except ValueError as e:

    print("Error:", e)
    exit()

while True:

    print("\n========== BANK MENU ==========")

    print("1. Deposit Money")
    print("2. Withdraw Money")
    print("3. Check Balance")
    print("4. Add Interest")
    print("5. Balance Over Time Chart")
    print("6. Monthly Deposit/Withdrawal Chart")
    print("7. Detect Unusual Transactions")
    print("8. View Transaction History")
    print("9. Exit")

    option = input("\nEnter your choice: ")

    try:

        if option == "1":

            amount = float(input("Enter deposit amount: "))
            account.deposit(amount)

        elif option == "2":

            amount = float(input("Enter withdrawal amount: "))
            account.withdraw(amount)

        elif option == "3":

            account.show_balance()

        elif option == "4":

            if isinstance(account, SavingsAccount):
                account.add_interest()
            else:
                print("Interest is only available for Savings Account.")

        elif option == "5":

            balance_chart()

        elif option == "6":

            monthly_chart()

        elif option == "7":

            detect_outliers()

        elif option == "8":

            records = read_transactions()

            print("\n========== TRANSACTION HISTORY ==========")

            for r in records:
                print(r)

        elif option == "9":

            print("Thank you for using Bank Account Simulator!")
            break

        else:

            print("Invalid choice!")

    except InsufficientBalanceError as e:

        print("Transaction Error:", e)

    except ValueError as e:

        print("Input Error:", e)
