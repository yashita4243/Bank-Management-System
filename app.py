
import json
from pathlib import Path
import random
import string
from datetime import datetime
import streamlit as st


# ---------------- BANK CLASS ----------------

class Bank:

    database = 'data.json'
    data = []

    try:
        if Path(database).exists():
            with open(database) as db:
                data = json.load(db)
        else:
            with open(database, "w") as db:
                json.dump([], db)

    except Exception as err:
        print(f"An error occurred: {err}")

    @staticmethod
    def __update():
        with open(Bank.database, "w") as db:
            json.dump(Bank.data, db, indent=4)

    @staticmethod
    def __account_generation():

        alpha = random.choices(string.ascii_letters, k=3)
        num = random.choices(string.digits, k=3)
        spchar = random.choices("!@#$%^&*", k=1)

        id = alpha + num + spchar
        random.shuffle(id)

        return "".join(id)

    # ---------------- CREATE ACCOUNT ----------------

    def CreateAccount(self, name, email, age, pin):

        if age < 18:
            return False, "You are underage."

        if len(str(pin)) != 4:
            return False, "PIN must contain 4 digits."

        if not name.strip() or not email.strip():
            return False, "Please fill all details."

        info = {
            "Name": name,
            "Email": email,
            "Age": age,
            "Pin": pin,
            "Account_No.": Bank.__account_generation(),
            "Balance": 0,
            "Transactions": []
        }

        Bank.data.append(info)
        Bank.__update()

        return True, info

    # ---------------- DEPOSIT MONEY ----------------

    def DepositMoney(self, accno, pinn, amount):

        userdata = [
            i for i in Bank.data
            if i["Account_No."] == accno
            and i["Pin"] == pinn
        ]

        if not userdata:
            return False, "Account not found!"

        if amount <= 0:
            return False, "Enter a valid amount."

        for i in userdata:

            i["Balance"] += amount

            i.setdefault("Transactions", []).append({
                "Type": "Deposit",
                "Amount": amount,
                "Date & Time": datetime.now().strftime(
                    "%d-%m-%Y %I:%M:%S %p"
                ),
                "Balance": i["Balance"]
            })

        Bank.__update()

        return True, userdata[0]["Balance"]

    # ---------------- WITHDRAW MONEY ----------------

    def WithdrawMoney(self, accno, pinn, amount):

        userdata = [
            i for i in Bank.data
            if i["Account_No."] == accno
            and i["Pin"] == pinn
        ]

        if not userdata:
            return False, "Account not found!"

        if amount <= 0:
            return False, "Enter a valid amount."

        for i in userdata:

            if i["Balance"] < amount:
                return False, "Insufficient balance!"

            i["Balance"] -= amount

            i.setdefault("Transactions", []).append({
                "Type": "Withdraw",
                "Amount": amount,
                "Date & Time": datetime.now().strftime(
                    "%d-%m-%Y %I:%M:%S %p"
                ),
                "Balance": i["Balance"]
            })

        Bank.__update()

        return True, userdata[0]["Balance"]

    # ---------------- DISPLAY INFO ----------------

    def DisplayInfo(self, accno, pinn):

        userdata = [
            i for i in Bank.data
            if i["Account_No."] == accno
            and i["Pin"] == pinn
        ]

        if not userdata:
            return None

        return userdata[0]

    # ---------------- TRANSACTION HISTORY ----------------

    def GetTransactionHistory(self, accno, pinn):

        userdata = [
            i for i in Bank.data
            if i["Account_No."] == accno
            and i["Pin"] == pinn
        ]

        if not userdata:
            return None

        return userdata[0].get("Transactions", [])

    # ---------------- UPDATE INFO ----------------

    def UpdateInfo(self, accno, pinn, name, email, newpin):

        userdata = [
            i for i in Bank.data
            if i["Account_No."] == accno
            and i["Pin"] == pinn
        ]

        if not userdata:
            return False, "Account not found!"

        user = userdata[0]

        if name.strip():
            user["Name"] = name

        if email.strip():
            user["Email"] = email

        if newpin:
            if not newpin.isdigit() or len(newpin) != 4:
                return False, "PIN must contain 4 digits."

            user["Pin"] = int(newpin)

        Bank.__update()

        return True, "Information updated successfully!"

    # ---------------- DELETE ACCOUNT ----------------

    def DeleteAccount(self, accno, pinn):

        userdata = [
            i for i in Bank.data
            if i["Account_No."] == accno
            and i["Pin"] == pinn
        ]

        if not userdata:
            return False, "Account not found!"

        Bank.data.remove(userdata[0])
        Bank.__update()

        return True, "Account deleted successfully!"


# ---------------- STREAMLIT FRONTEND ----------------

user = Bank()

st.set_page_config(
    page_title="Bank Management System",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 BANK MANAGEMENT SYSTEM")

st.sidebar.title("Bank Menu")

response = st.sidebar.selectbox(
    "Select your choice",
    [
        "Home",
        "Create Account",
        "Deposit Money",
        "Withdraw Money",
        "Access Information",
        "Transaction History",
        "Update Information",
        "Delete Account"
    ]
)


# ---------------- HOME ----------------

if response == "Home":

    st.subheader("Welcome to Our Bank!")

    col1, col2 = st.columns(2)

    col1.metric("Total Accounts", len(Bank.data))

    total_balance = sum(
        i["Balance"] for i in Bank.data
    )

    col2.metric("Total Balance", f"₹{total_balance}")


# ---------------- CREATE ACCOUNT ----------------

elif response == "Create Account":

    st.subheader("Create Your Account")

    with st.form("create"):

        name = st.text_input("Enter your name")
        email = st.text_input("Enter your email")
        age = st.number_input("Enter your age", min_value=1)
        pin = st.text_input("Enter 4 digit PIN", type="password")

        submit = st.form_submit_button("Create Account")

        if submit:

            if not pin.isdigit() or len(pin) != 4:
                st.error("PIN must contain exactly 4 digits.")

            else:
                success, result = user.CreateAccount(
                    name, email, int(age), int(pin)
                )

                if success:

                    st.success("Account created successfully!")

                    st.write("Your Account Details:")
                    st.write("Name:", result["Name"])
                    st.write("Email:", result["Email"])
                    st.write("Account Number:", result["Account_No."])
                    st.write("Balance:", result["Balance"])

                    st.warning("Please save your account number.")

                else:
                    st.error(result)


# ---------------- DEPOSIT ----------------

elif response == "Deposit Money":

    st.subheader("Deposit Money")

    with st.form("deposit"):

        accno = st.text_input("Enter Account Number")
        pinn = st.text_input("Enter PIN", type="password")
        amount = st.number_input("Enter amount", min_value=0)

        submit = st.form_submit_button("Deposit")

        if submit:

            if not pinn.isdigit():
                st.error("Invalid PIN")

            else:
                success, result = user.DepositMoney(
                    accno, int(pinn), amount
                )

                if success:

                    st.success("Money deposited successfully!")
                    st.metric("Current Balance", f"₹{result}")

                else:
                    st.error(result)


# ---------------- WITHDRAW ----------------

elif response == "Withdraw Money":

    st.subheader("Withdraw Money")

    with st.form("withdraw"):

        accno = st.text_input("Enter Account Number")
        pinn = st.text_input("Enter PIN", type="password")
        amount = st.number_input("Enter amount", min_value=0)

        submit = st.form_submit_button("Withdraw")

        if submit:

            if not pinn.isdigit():
                st.error("Invalid PIN")

            else:
                success, result = user.WithdrawMoney(
                    accno, int(pinn), amount
                )

                if success:

                    st.success("Money withdrawn successfully!")
                    st.metric("Remaining Balance", f"₹{result}")

                else:
                    st.error(result)


# ---------------- DISPLAY INFO ----------------

elif response == "Access Information":

    st.subheader("Your Account Information")

    with st.form("display"):

        accno = st.text_input("Enter Account Number")
        pinn = st.text_input("Enter PIN", type="password")

        submit = st.form_submit_button("Show Information")

        if submit:

            if not pinn.isdigit():
                st.error("Invalid PIN")

            else:
                result = user.DisplayInfo(accno, int(pinn))

                if result:

                    st.success("Account found!")

                    for key, value in result.items():

                        if key != "Transactions":
                            st.write(f"**{key}:** {value}")

                else:
                    st.error("Account not found!")


# ---------------- TRANSACTION HISTORY ----------------

elif response == "Transaction History":

    st.subheader("📋 Your Transaction History")

    with st.form("transaction_history"):

        accno = st.text_input("Enter Account Number")
        pinn = st.text_input("Enter PIN", type="password")

        submit = st.form_submit_button("Show Transaction History")

        if submit:

            if not pinn.isdigit():
                st.error("Invalid PIN")

            else:
                transactions = user.GetTransactionHistory(
                    accno, int(pinn)
                )

                if transactions is None:

                    st.error("Account not found!")

                elif not transactions:

                    st.info("No transactions found for this account.")

                else:

                    st.success(
                        f"{len(transactions)} transaction(s) found."
                    )

                    for transaction in reversed(transactions):

                        with st.container(border=True):

                            col1, col2 = st.columns(2)

                            col1.write(
                                f"**Transaction Type:** {transaction['Type']}"
                            )

                            col1.write(
                                f"**Date & Time:** {transaction['Date & Time']}"
                            )

                            col2.write(
                                f"**Amount:** ₹{transaction['Amount']}"
                            )

                            col2.write(
                                f"**Remaining Balance:** ₹{transaction['Balance']}"
                            )

                    st.divider()

                    st.subheader("Transaction Summary")

                    total_deposit = sum(
                        t["Amount"] for t in transactions
                        if t["Type"] == "Deposit"
                    )

                    total_withdraw = sum(
                        t["Amount"] for t in transactions
                        if t["Type"] == "Withdraw"
                    )

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Total Deposited",
                        f"₹{total_deposit}"
                    )

                    col2.metric(
                        "Total Withdrawn",
                        f"₹{total_withdraw}"
                    )


# ---------------- UPDATE INFO ----------------

elif response == "Update Information":

    st.subheader("Update Your Information")

    with st.form("update"):

        accno = st.text_input("Enter Account Number")
        pinn = st.text_input("Enter Current PIN", type="password")

        st.write("Leave fields empty if you don't want to change them.")

        name = st.text_input("New Name")
        email = st.text_input("New Email")
        newpin = st.text_input("New PIN", type="password")

        submit = st.form_submit_button("Update Information")

        if submit:

            if not pinn.isdigit():
                st.error("Invalid PIN")

            else:
                success, result = user.UpdateInfo(
                    accno, int(pinn), name, email, newpin
                )

                if success:
                    st.success(result)

                else:
                    st.error(result)


# ---------------- DELETE ACCOUNT ----------------

elif response == "Delete Account":

    st.subheader("Delete Your Account")

    with st.form("delete"):

        accno = st.text_input("Enter Account Number")
        pinn = st.text_input("Enter PIN", type="password")

        confirm = st.checkbox(
            "I really want to delete my account."
        )

        submit = st.form_submit_button("Delete Account")

        if submit:

            if not confirm:
                st.warning("Please confirm before deleting.")

            elif not pinn.isdigit():
                st.error("Invalid PIN")

            else:
                success, result = user.DeleteAccount(
                    accno, int(pinn)
                )

                if success:
                    st.success(result)

                else:
                    st.error(result)


# ---------------- FOOTER ----------------

st.divider()

st.caption("Bank Management System | Created using Python & Streamlit")
