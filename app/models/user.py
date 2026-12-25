from datetime import date
from app.models.transaction import Transaction
import json
import app.report as report
from app.models.investment import Investment
from app.models import Category
from sqlalchemy import or_

#helpers
def available(session, user, type_):
        return session.query(Category).filter(
            Category.type == type_,
            or_(Category.user_id == user.id, Category.user_id.is_(None)),
        ).order_by(Category.user_id.nulls_first(), Category.name).all()


class User:
    address = "app/data/users.json"
    def __init__(self, first_name, last_name,username, password,liquid,investments=None,Ecategories=None,
                 Icategories=None):
        self.first = first_name
        self.last = last_name
        self.username = username
        self.password = password
        self.liquid = liquid
        self.net_worth = self.liquid
        self.last_login = date.today()
        self.db_address = f"app/data/trans/{self.username}_actions.csv"
        self.investments:list[Investment] = investments if investments is not None else []
        self.Ecategories = Ecategories if Ecategories is not None else ["internet", "transportation"]
        self.Icategories = Icategories if Icategories is not None else ["dad allowance", "mom gift", "salary"]
    def add_investment(self, new_investment:Investment):
        self.investments.append(new_investment)
    def check_investments(self):
        new_list = []
        for investment in self.investments:
            if not investment.is_empty():
                new_list.append(investment)
        self.investments = new_list
    def add_category(self, new_category, type):
        if type==1:
            self.Icategories.append(new_category)
        else:
            self.Ecategories.append(new_category)
    def action(self,new_action:Transaction):
        self.liquid += new_action.type*new_action.amount
        new_action.add_to_file(self.db_address)
        self.add_file()
    def login(self):
        self.last_login = date.today()
    @classmethod
    def find_user_dict(cls, username):
        try:
            with open(cls.address,"r") as f:
                users =  json.load(f)["users"]
        except FileNotFoundError:
            users = []
        if not users:
            return {}
        for user in users:
            if user["username"]==username:
                return user 
        else:
            return {} 
    @classmethod
    def find_user(cls, username):
        if user:=User.find_user_dict(username):
            return User.read_dict(user)
    @staticmethod
    def read_dict(user_dict):
        inves = User.read_investment_list(user_dict["investments"])
        new_user = User(user_dict["first_name"],user_dict["last_name"],user_dict["username"],
                        user_dict["password"],user_dict["liquid"],inves,
                        user_dict["Ecategories"],user_dict["Icategories"])
        return new_user
    def investments_list(self):
        return [investment.to_dict() for investment in self.investments]
    @staticmethod
    def read_investment_list(inv_li):
        return [Investment.read_dict(inv) for inv in inv_li]
    def add_file(self):
        investments = self.investments_list()
        new_user = {"first_name":self.first,"last_name":self.last,"username":self.username,
                    "password":self.password,"Ecategories":self.Ecategories,
                    "Icategories":self.Icategories,"investments":investments,"liquid":self.liquid}
        try:
            with open(User.address,"r") as f:
                old_dict = json.load(f)
                users = old_dict["users"]
        except FileNotFoundError:
            old_dict = {"users":[]}
            users = []
        if old_user :=self.find_user_dict(self.username):
            users.remove(old_user)
        users.append(new_user)
        old_dict["users"] = users
        with open(User.address, "w") as f:
            json.dump(old_dict,f, indent=4)
    def make_report(self, rtype, **kwrg):
        if rtype==1:
            return report.Monthly(address=self.db_address,**kwrg)
        elif rtype==2:
            return report.Annual(address=self.db_address,**kwrg)
        elif rtype==3:
            return report.Net(address=self.db_address,**kwrg)

