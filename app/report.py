import plotly.express as px
import pandas as pd
from datetime import date as dt
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import TransactionS
from app.database import engine

class Report:
    @staticmethod
    def read_file(user_id : int, db:Session):
        stmt = select(TransactionS).where(TransactionS.user_id == user_id)
        df = pd.read_sql(stmt, engine)
        return df
class Monthly(Report):
    def __init__(self, user_id, db, month):
        df = self.read_file(user_id,db)
        print(df)
        self.first = self.style_fig(self.compare_chart(df, month))
        self.second = self.style_fig(self.expense_pie(df, month))
        self.third = self.style_fig(self.income_pie(df, month))
    @staticmethod
    def style_fig(fig):
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Instrument Sans, sans-serif", color="#f0e9fb"),
            colorway=["#b997ff", "#74e3b4", "#ff8fa0", "#ffd479", "#7cc4ff", "#e59bff"],
            margin=dict(l=40, r=20, t=20, b=40),
        )
        return fig
    @staticmethod
    def compare_chart(df:pd.DataFrame, month):
        filtered_income = df[(df["type"]==1) & (df["month"]==month)]
        filtered_expense = df[(df["type"]==0) & (df["month"]==month)] 
        income = filtered_income["amount"].sum()
        expense = filtered_expense["amount"].sum()
        df = pd.DataFrame({
            "label" : ["income", "expense"],
            "value" : [income, expense]
        })
        fig = px.histogram(
            df,
            x='label',
            y='value',
            color_discrete_map={'label': 'green', 'value': 'red'},
        )
        return fig
    @staticmethod
    def expense_pie(df:pd.DataFrame, month):
        filtered = df[(df["type"]==0) & (df["month"]==month)] 
        final = filtered[["category","amount"]]
        df_grouped = final.groupby('category', as_index=False)['amount'].sum()
        return px.pie(df_grouped, values='amount', names='category')
    @staticmethod
    def income_pie(df:pd.DataFrame, month):
        filtered = df[(df["type"]==1) & (df["month"]==month)] 
        final = filtered[["category","amount"]]
        df_grouped = final.groupby('category', as_index=False)['amount'].sum()
        return px.pie(df_grouped, values='amount', names='category')
class Annual(Report):
    def __init__(self,user_id,db, year):
        df = self.read_file(user_id,db)
        print(df)
        self.first = self.style_fig(self.compare_chart(df, year))
        self.second = self.style_fig(self.expense_pie(df, year))
        self.third = self.style_fig(self.income_pie(df, year))
    @staticmethod
    def style_fig(fig):
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Instrument Sans, sans-serif", color="#f0e9fb"),
            colorway=["#b997ff", "#74e3b4", "#ff8fa0", "#ffd479", "#7cc4ff", "#e59bff"],
            margin=dict(l=40, r=20, t=20, b=40),
        )
        return fig
    @staticmethod
    def income_pie(df:pd.DataFrame, year):
        filtered = df[(df["type"]==1) & (df["year"]==year)] 
        final = filtered[["category","amount"]]
        df_grouped = final.groupby('category', as_index=False)['amount'].sum()
        return px.pie(df_grouped, values='amount', names='category')
    @staticmethod
    def expense_pie(df:pd.DataFrame, year):
            filtered = df[(df["type"]==0) & (df["year"]==year)] 
            final = filtered[["category","amount"]]
            df_grouped = final.groupby('category', as_index=False)['amount'].sum()
            return px.pie(df_grouped, values='amount', names='category')
    @staticmethod
    def compare_chart(df:pd.DataFrame, year):
        filtered_income = df[(df["type"]==1) & (df["year"]==year)]
        filtered_expense = df[(df["type"]==0) & (df["year"]==year)] 
        income = filtered_income["amount"].sum()
        expense = filtered_expense["amount"].sum()
        df = pd.DataFrame({
            "label" : ["income", "expense"],
            "value" : [income, expense]
        })
        fig = px.histogram(
            df,
            x='label',
            y='value',
            color_discrete_map={'label': 'green', 'value': 'red'},
        )
        return fig
class Net(Report):
    def __init__(self,user_id,db, date,net_worth):
        df = self.read_file(user_id,db)
        df = df[df["date"]>=date]
        df = df.assign(change= -df["amount"] *df["type"])
        df = pd.DataFrame(df.groupby(["date"],as_index=False)["change"].sum())

        df = df.sort_values(by=["date"],ascending=False)

        df["net"] = df["change"].cumsum()+net_worth
        df = df[["net","date"]]
        newrow = {"date" : str(dt.today()), "net": net_worth}
        df = pd.concat([pd.DataFrame([newrow]),df],ignore_index=False)
        self.first = self.style_fig(px.line(df,x="date",y="net"))
    @staticmethod
    def style_fig(fig):
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Instrument Sans, sans-serif", color="#f0e9fb"),
            colorway=["#b997ff", "#74e3b4", "#ff8fa0", "#ffd479", "#7cc4ff", "#e59bff"],
            margin=dict(l=40, r=20, t=20, b=40),
        )
        return fig

        
        