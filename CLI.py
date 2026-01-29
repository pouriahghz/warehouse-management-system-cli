#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Optional, List
import os
import re


# -------------------------
# Config
# -------------------------
ITEMS_FILE = "data_items.txt"
USERS_FILE = "data_users.txt"
LOG_FILE = "logs.txt"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin"

DEFAULT_USER_BALANCE = 5000

PASSWORD_MIN_LEN = 4
NAME_PATTERN = re.compile(r"^[A-Za-z0-9_]+$")


# -------------------------
# Models
# -------------------------
@dataclass
class Item:
    name: str
    price: int
    stock: int


@dataclass
class User:
    username: str
    password: str
    balance: int


# -------------------------
# Errors
# -------------------------
class ValidationError(Exception):
    """Input error that must not crash the app."""


# -------------------------
# Helpers
# -------------------------
def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def ensure_int(s: str, field: str) -> int:
    s = s.strip()
    if s == "":
        raise ValidationError(f"{field}: مقدار نمی‌تواند خالی باشد.")
    if s.startswith(("+", "-")):
        digits = s[1:]
        if not digits.isdigit():
            raise ValidationError(f"{field}: باید عدد صحیح باشد.")
    else:
        if not s.isdigit():
            raise ValidationError(f"{field}: باید عدد صحیح باشد.")
    return int(s)


def require_non_negative(n: int, field: str) -> None:
    if n < 0:
        raise ValidationError(f"{field}: نباید منفی باشد.")


def require_positive(n: int, field: str) -> None:
    if n <= 0:
        raise ValidationError(f"{field}: باید بزرگتر از صفر باشد.")


def validate_safe_name(s: str, field: str) -> str:
    s = s.strip()
    if not s:
        raise ValidationError(f"{field}: نمی‌تواند خالی باشد.")
    if " " in s:
        raise ValidationError(f"{field}: نباید فاصله داشته باشد.")
    if not NAME_PATTERN.match(s):
        raise ValidationError(f"{field}: فقط حروف انگلیسی، عدد و _ مجاز است.")
    return s


def normalize_item_name(name: str) -> str:
    return validate_safe_name(name, "نام کالا")


def normalize_username(name: str) -> str:
    return validate_safe_name(name, "نام کاربری")


def validate_password(pw: str) -> None:
    if len(pw) < PASSWORD_MIN_LEN:
        raise ValidationError("رمز عبور حداقل ۴ کاراکتر باشد.")


def hr() -> None:
    print("-" * 40)


# -------------------------
# Logger (A+ optional)
# -------------------------
class Logger:
    def __init__(self, filepath: str):
        self.filepath = filepath
        if not os.path.exists(self.filepath):
            with open(self.filepath, "w", encoding="utf-8") as f:
                f.write("time | actor | operation | status | details\n")

    def log(self, actor: str, operation: str, status: str, details: str = "") -> None:
        with open(self.filepath, "a", encoding="utf-8") as f:
            f.write(f"{now_str()} | {actor} | {operation} | {status} | {details}\n")


# -------------------------
# Storage (txt persistence)
# -------------------------
class Storage:
    def __init__(self, items_path: str, users_path: str):
        self.items_path = items_path
        self.users_path = users_path
        self._ensure_files()

    def _ensure_files(self) -> None:
        if not os.path.exists(self.items_path):
            with open(self.items_path, "w", encoding="utf-8") as f:
                f.write("# name|price|stock\n")
        if not os.path.exists(self.users_path):
            with open(self.users_path, "w", encoding="utf-8") as f:
                f.write("# username|password|balance\n")

    def load_items(self) -> Dict[str, Item]:
        items: Dict[str, Item] = {}
        with open(self.items_path, "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split("|")
                if len(parts) != 3:
                    continue
                name, price_s, stock_s = parts
                try:
                    price = int(price_s)
                    stock = int(stock_s)
                except ValueError:
                    continue
                if not name:
                    continue
                if price <= 0 or stock < 0:
                    continue
                items[name] = Item(name=name, price=price, stock=stock)
        return items

    def save_items(self, items: Dict[str, Item]) -> None:
        with open(self.items_path, "w", encoding="utf-8") as f:
            f.write("# name|price|stock\n")
            for it in items.values():
                f.write(f"{it.name}|{it.price}|{it.stock}\n")

    def load_users(self) -> Dict[str, User]:
        users: Dict[str, User] = {}
        with open(self.users_path, "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split("|")
                if len(parts) != 3:
                    continue
                username, password, balance_s = parts
                try:
                    balance = int(balance_s)
                except ValueError:
                    continue
                if not username or not password:
                    continue
                if balance < 0:
                    continue
                users[username] = User(username=username, password=password, balance=balance)
        return users

    def save_users(self, users: Dict[str, User]) -> None:
        with open(self.users_path, "w", encoding="utf-8") as f:
            f.write("# username|password|balance\n")
            for u in users.values():
                f.write(f"{u.username}|{u.password}|{u.balance}\n")


# -------------------------
# Help texts
# -------------------------
USER_COMMANDS_ORDER = ["show", "buy", "balance", "help", "exit"]
ADMIN_COMMANDS_ORDER = ["show", "add", "remove", "rename", "price", "stock", "addbulk", "credit", "users", "help", "exit", "selftest"]

USER_HELP = {
    "show": "show\n  نمایش تمام کالاها\nshow ITEM\n  نمایش اطلاعات یک کالا",
    "buy": "buy ITEM NUM\n  خرید کالا (NUM عدد صحیح مثبت)\n  مثال: buy apple 10",
    "balance": "balance\n  نمایش موجودی کیف پول",
    "help": "help\n  نمایش لیست دستورات\nhelp CMD\n  نمایش راهنمای یک دستور\n  مثال: help buy",
    "exit": "exit\n  خروج از سیستم",
}

ADMIN_HELP = {
    **USER_HELP,
    "add": "add ITEM PRICE [STOCK]\n  افزودن کالا (قیمت>0، موجودی>=0)\n  مثال: add apple 1500 30",
    "remove": "remove ITEM\n  حذف کالا\n  مثال: remove apple",
    "rename": "rename ITEM NEWNAME\n  تغییر نام کالا\n  مثال: rename apple orange",
    "price": "price ITEM NEWPRICE\n  تغییر قیمت کالا\n  مثال: price apple 2000",
    "stock": "stock ITEM AMOUNT\n  تنظیم موجودی کالا (AMOUNT غیرمنفی)\n  مثال: stock apple 50",
    "credit": "credit USER AMOUNT\n  افزایش موجودی کیف پول کاربر (AMOUNT مثبت)\n  مثال: credit ali 1000",
    "addbulk": "addbulk ...\n  حالت ۱ (زوج): addbulk item1 price1 item2 price2 ...\n  حالت ۲ (مضرب ۳): addbulk item1 price1 stock1 item2 price2 stock2 ...\n"
              "  مثال: addbulk apple 1500 10 banana 800 5",
    "users": "users\n  نمایش لیست کاربران",
    "selftest": "selftest\n  اجرای تست سناریویی (فقط مدیر)",
}


# -------------------------
# Core App
# -------------------------
class WMSApp:
    def __init__(self):
        self.storage = Storage(ITEMS_FILE, USERS_FILE)
        self.logger = Logger(LOG_FILE)

        self.items = self.storage.load_items()
        self.users = self.storage.load_users()

        self.actor = "guest"
        self.is_admin = False
        self.current_user: Optional[User] = None

    # ---- Auth
    def login_flow(self) -> None:
        print("=== WMS CLI ===")
        print("1) Login")
        print("2) Sign up")
        choice = input("Choose (1/2): ").strip()
        try:
            if choice == "2":
                self.signup()
            self.login()
        except ValidationError as e:
            self._fail("auth", str(e))
            self.login_flow()

    def signup(self) -> None:
        username = normalize_username(input("New username: "))
        if username == ADMIN_USERNAME:
            raise ValidationError("این نام کاربری رزرو شده است.")
        if username in self.users:
            raise ValidationError("این نام کاربری قبلاً وجود دارد.")

        password = input("New password: ").strip()
        if not password:
            raise ValidationError("رمز عبور نمی‌تواند خالی باشد.")
        validate_password(password)

        self.users[username] = User(username=username, password=password, balance=DEFAULT_USER_BALANCE)
        self.storage.save_users(self.users)

        self._ok(username, "signup", f"balance={DEFAULT_USER_BALANCE}")
        print(f"ثبت‌نام انجام شد. موجودی اولیه: {DEFAULT_USER_BALANCE}")

    def login(self) -> None:
        username = normalize_username(input("Username: "))
        password = input("Password: ").strip()

        if username == ADMIN_USERNAME:
            if password != ADMIN_PASSWORD:
                raise ValidationError("رمز عبور مدیر اشتباه است.")
            self.is_admin = True
            self.actor = "admin"
            self.current_user = None
            self._ok("admin", "login", "role=admin")
            print("ورود مدیر موفق.")
            return

        u = self.users.get(username)
        if not u:
            raise ValidationError("کاربر یافت نشد.")
        if u.password != password:
            raise ValidationError("رمز عبور اشتباه است.")

        self.is_admin = False
        self.actor = username
        self.current_user = u
        self._ok(username, "login", "role=user")
        print(f"ورود کاربر موفق. سلام {username}!")

    # ---- Logging wrappers + uniform messages
    def _ok(self, actor: str, op: str, details: str = "") -> None:
        self.logger.log(actor, op, "OK", details)

    def _fail(self, op: str, msg: str) -> None:
        print("خطا:", msg)
        self.logger.log(self.actor, op, "FAIL", msg)

    def _info(self, msg: str) -> None:
        print(msg)

    # ---- REPL
    def run(self) -> None:
        self.login_flow()
        self._info("برای دیدن دستورات: help")
        while True:
            try:
                cmdline = input(f"{self.actor}> ").strip()
                if not cmdline:
                    continue
                self.handle_command(cmdline)
            except ValidationError as e:
                self._fail("command", str(e))
            except KeyboardInterrupt:
                print("\nخروج")
                break

    # ---- Dispatcher
    def handle_command(self, cmdline: str) -> None:
        parts = cmdline.split()
        cmd = parts[0].lower()
        args = parts[1:]

        if cmd == "exit":
            self._ok(self.actor, "exit")
            raise KeyboardInterrupt

        if cmd == "help":
            self.cmd_help(args); return
        if cmd == "show":
            self.cmd_show(args); return
        if cmd == "balance":
            self.cmd_balance(args); return
        if cmd == "buy":
            self.cmd_buy(args); return

        admin_cmds = {"add", "remove", "rename", "price", "stock", "credit", "addbulk", "users", "selftest"}
        if cmd in admin_cmds:
            if not self.is_admin:
                raise ValidationError("این دستور فقط برای مدیر است.")
            getattr(self, f"cmd_{cmd}")(args)
            return

        raise ValidationError("دستور نامعتبر! از help استفاده کن.")

    # ---- Help
    def cmd_help(self, args: List[str]) -> None:
        table = ADMIN_HELP if self.is_admin else USER_HELP
        order = ADMIN_COMMANDS_ORDER if self.is_admin else USER_COMMANDS_ORDER

        if len(args) == 0:
            hr()
            print("دستورات موجود:")
            for c in order:
                print("-", c)
            hr()
            print("برای توضیح هر دستور: help CMD")
            self._ok(self.actor, "help", "list")
            return

        if len(args) == 1:
            target = args[0].lower()
            text = table.get(target)
            if not text:
                raise ValidationError("برای این دستور راهنما وجود ندارد.")
            hr()
            print(text)
            hr()
            self._ok(self.actor, "help", f"cmd={target}")
            return

        raise ValidationError("فرمت: help یا help CMD")

    # ---- Show
    def cmd_show(self, args: List[str]) -> None:
        if len(args) == 0:
            if not self.items:
                print("(هیچ کالایی ثبت نشده)")
                self._ok(self.actor, "show", "all-empty")
                return

            print("نام کالا | قیمت | موجودی")
            print("-" * 26)
            for it in self.items.values():
                print(f"{it.name} | {it.price} | {it.stock}")
            self._ok(self.actor, "show", "all")
            return

        if len(args) == 1:
            name = normalize_item_name(args[0])
            it = self.items.get(name)
            if not it:
                raise ValidationError("کالا یافت نشد.")
            hr()
            print(f"نام: {it.name}")
            print(f"قیمت: {it.price}")
            print(f"موجودی: {it.stock}")
            hr()
            self._ok(self.actor, "show", f"item={name}")
            return

        raise ValidationError("فرمت: show یا show ITEM")

    # ---- Balance
    def cmd_balance(self, args: List[str]) -> None:
        if args:
            raise ValidationError("فرمت: balance")
        if self.is_admin:
            raise ValidationError("مدیر کیف پول ندارد.")
        assert self.current_user is not None
        print("موجودی:", self.current_user.balance)
        self._ok(self.actor, "balance", f"balance={self.current_user.balance}")

    # ---- Buy
    def cmd_buy(self, args: List[str]) -> None:
        if self.is_admin:
            raise ValidationError("مدیر خرید انجام نمی‌دهد.")
        if len(args) != 2:
            raise ValidationError("فرمت: buy ITEM NUM")

        item_name = normalize_item_name(args[0])
        num = ensure_int(args[1], "تعداد")
        require_positive(num, "تعداد")

        it = self.items.get(item_name)
        if not it:
            raise ValidationError("کالا یافت نشد.")
        if it.stock < num:
            raise ValidationError("موجودی کالا کافی نیست.")

        assert self.current_user is not None
        total_cost = it.price * num
        if self.current_user.balance < total_cost:
            raise ValidationError("موجودی کیف پول کافی نیست.")

        it.stock -= num
        old_bal = self.current_user.balance
        self.current_user.balance -= total_cost

        self.storage.save_items(self.items)
        self.storage.save_users(self.users)

        print(f"خرید موفق: {item_name} x{num}")
        print(f"پرداخت: {total_cost}")
        print(f"موجودی کیف پول: {old_bal} -> {self.current_user.balance}")
        self._ok(self.actor, "buy", f"{item_name} x{num} cost={total_cost}")

    # ---- Admin: users
    def cmd_users(self, args: List[str]) -> None:
        if args:
            raise ValidationError("فرمت: users")
        if not self.users:
            print("(هیچ کاربری ثبت نشده)")
        else:
            print("username | balance")
            print("-" * 18)
            for u in self.users.values():
                print(f"{u.username} | {u.balance}")
        self._ok(self.actor, "users", "list")

    # ---- Admin: add
    def cmd_add(self, args: List[str]) -> None:
        if len(args) not in (2, 3):
            raise ValidationError("فرمت: add ITEM PRICE [STOCK]")

        name = normalize_item_name(args[0])
        price = ensure_int(args[1], "قیمت")
        require_positive(price, "قیمت")

        stock = 0
        if len(args) == 3:
            stock = ensure_int(args[2], "موجودی")
            require_non_negative(stock, "موجودی")

        if name in self.items:
            raise ValidationError("این کالا قبلاً وجود دارد.")

        self.items[name] = Item(name=name, price=price, stock=stock)
        self.storage.save_items(self.items)

        print(f"کالا اضافه شد: {name} | قیمت={price} | موجودی={stock}")
        self._ok(self.actor, "add", f"{name} price={price} stock={stock}")

    # ---- Admin: stock
    def cmd_stock(self, args: List[str]) -> None:
        if len(args) != 2:
            raise ValidationError("فرمت: stock ITEM AMOUNT")
        name = normalize_item_name(args[0])
        amount = ensure_int(args[1], "موجودی")
        require_non_negative(amount, "موجودی")

        it = self.items.get(name)
        if not it:
            raise ValidationError("کالا یافت نشد.")

        old = it.stock
        it.stock = amount
        self.storage.save_items(self.items)

        print(f"موجودی تنظیم شد: {name} | {old} -> {amount}")
        self._ok(self.actor, "stock", f"{name} {old}->{amount}")

    # ---- Admin: remove
    def cmd_remove(self, args: List[str]) -> None:
        if len(args) != 1:
            raise ValidationError("فرمت: remove ITEM")
        name = normalize_item_name(args[0])
        if name not in self.items:
            raise ValidationError("کالا یافت نشد.")
        del self.items[name]
        self.storage.save_items(self.items)
        print("کالا حذف شد:", name)
        self._ok(self.actor, "remove", f"item={name}")

    # ---- Admin: rename
    def cmd_rename(self, args: List[str]) -> None:
        if len(args) != 2:
            raise ValidationError("فرمت: rename ITEM NEWNAME")
        old = normalize_item_name(args[0])
        new = normalize_item_name(args[1])

        if old not in self.items:
            raise ValidationError("کالا یافت نشد.")
        if new in self.items:
            raise ValidationError("نام جدید تکراری است.")

        it = self.items.pop(old)
        it.name = new
        self.items[new] = it
        self.storage.save_items(self.items)

        print(f"نام کالا تغییر کرد: {old} -> {new}")
        self._ok(self.actor, "rename", f"{old}->{new}")

    # ---- Admin: price
    def cmd_price(self, args: List[str]) -> None:
        if len(args) != 2:
            raise ValidationError("فرمت: price ITEM NEWPRICE")
        name = normalize_item_name(args[0])
        new_price = ensure_int(args[1], "قیمت جدید")
        require_positive(new_price, "قیمت جدید")

        it = self.items.get(name)
        if not it:
            raise ValidationError("کالا یافت نشد.")

        old = it.price
        it.price = new_price
        self.storage.save_items(self.items)

        print(f"قیمت کالا تغییر کرد: {name} | {old} -> {new_price}")
        self._ok(self.actor, "price", f"{name} {old}->{new_price}")

    # ---- Admin: credit
    def cmd_credit(self, args: List[str]) -> None:
        if len(args) != 2:
            raise ValidationError("فرمت: credit USER AMOUNT")

        username = normalize_username(args[0])
        amount = ensure_int(args[1], "مقدار شارژ")
        require_positive(amount, "مقدار شارژ")

        u = self.users.get(username)
        if not u:
            raise ValidationError("کاربر یافت نشد.")

        old = u.balance
        u.balance += amount
        self.storage.save_users(self.users)

        print(f"شارژ انجام شد: {username} | {old} -> {u.balance} (+{amount})")
        self._ok(self.actor, "credit", f"user={username} {old}->{u.balance}")

    # ---- Admin: addbulk
    def cmd_addbulk(self, args: List[str]) -> None:
        if len(args) < 2:
            raise ValidationError("فرمت: addbulk ...")

        def is_int_token(t: str) -> bool:
            t = t.strip()
            if not t:
                return False
            if t.startswith(("+", "-")):
                t = t[1:]
            return t.isdigit()

        mode = None
        if len(args) % 3 == 0:
            triples_ok = True
            for i in range(2, len(args), 3):
                if not is_int_token(args[i]):
                    triples_ok = False
                    break
            if triples_ok:
                mode = "triples"

        if mode is None:
            if len(args) % 2 != 0:
                raise ValidationError("فرمت addbulk درست نیست (یا زوج یا مضرب ۳).")
            mode = "pairs"

        added = 0
        skipped = 0
        details: List[str] = []

        step = 3 if mode == "triples" else 2
        for i in range(0, len(args), step):
            try:
                name = normalize_item_name(args[i])
                price = ensure_int(args[i + 1], f"قیمت {name}")
                require_positive(price, f"قیمت {name}")

                stock = 0
                if mode == "triples":
                    stock = ensure_int(args[i + 2], f"موجودی {name}")
                    require_non_negative(stock, f"موجودی {name}")

                if name in self.items:
                    skipped += 1
                    details.append(f"skip:{name}(exists)")
                    continue

                self.items[name] = Item(name=name, price=price, stock=stock)
                added += 1
                details.append(f"add:{name}({price},{stock})")
            except ValidationError as e:
                skipped += 1
                details.append(f"skip:{args[i]}({e})")

        self.storage.save_items(self.items)
        print(f"addbulk تمام شد | mode={mode} | اضافه‌شده={added} | ردشده={skipped}")
        self._ok(self.actor, "addbulk", " ".join(details))

    # ---- Admin: selftest (Stage 4)
    def cmd_selftest(self, args: List[str]) -> None:
        if args:
            raise ValidationError("فرمت: selftest")

        print("selftest شروع شد")
        hr()

        def ok(msg: str) -> None:
            print("OK:", msg)

        def fail(msg: str) -> None:
            print("FAIL:", msg)

        # 1) add duplicate
        try:
            if "test_item" not in self.items:
                self.items["test_item"] = Item("test_item", 100, 1)
            self.cmd_add(["test_item", "100"])
            fail("add duplicate")
        except ValidationError:
            ok("add duplicate blocked")

        # 2) negative price
        try:
            self.cmd_add(["baditem", "-5"])
            fail("negative price")
        except ValidationError:
            ok("negative price blocked")

        # 3) rename to existing
        self.items["a"] = Item("a", 10, 1)
        self.items["b"] = Item("b", 10, 1)
        try:
            self.cmd_rename(["a", "b"])
            fail("rename to existing")
        except ValidationError:
            ok("rename conflict blocked")

        # cleanup
        self.items.pop("test_item", None)
        self.items.pop("baditem", None)
        self.items.pop("a", None)
        self.items.pop("b", None)
        self.storage.save_items(self.items)

        hr()
        print("selftest تمام شد")
        self._ok(self.actor, "selftest", "done")


if __name__ == "__main__":
    WMSApp().run()
