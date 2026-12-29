from typing import Literal
import pandas
from sqlalchemy import select
from sqlalchemy.orm import Session
from plotly.graph_objects import Figure
from app.account.models import User
from app.account.schemas import Kind
from app.ledger.models import Transaction
from app.report.schema import ReportResponse
import plotly.express as px
import pandas as pd
import datetime

def build(db, user_id: int, **filters) -> ReportResponse:
    df = read_file(user_id,db,**filters)
    return ReportResponse(by_category(df,Kind.OUT),by_category(df,Kind.IN),income_vs_expense(df))
     
def convert_charts(report:ReportResponse)->dict[str,str]:
    charts = {
        "chart1": report.first.to_html(
            full_html=False,
            include_plotlyjs="cdn"
        )
    }
    charts["chart2"] = report.second.to_html(
        full_html=False,
        include_plotlyjs=False
    )
    charts["chart3"] = report.third.to_html(
        full_html=False,
        include_plotlyjs=False
    )
    return charts
def make_report(user_id:int, db:Session, rtype:Literal["monthly", "annual", "net"], **kw)-> dict[str,str]:
    if rtype == "monthly" and "year" in kw and "month" in kw:
        return convert_charts(build(db, user_id, **{"year":kw["year"], "month":kw["month"]}))
    if rtype == "annual" and "year" in kw:
        return convert_charts(build(db, user_id, **{"year":kw["year"]}))


def read_file(user_id: int, db: Session, **filters):
        stmt = select(
            Transaction.date,
            Transaction.amount,
            Transaction.category,
            Transaction.type,
            Transaction.month,
            Transaction.year,
        ).where(Transaction.user_id == user_id)

        if "month" in filters:
            stmt = stmt.where(
                Transaction.month == filters["month"]
            )

        if "year" in filters:
            stmt = stmt.where(
                Transaction.year == filters["year"]
            )

        if "date" in filters:
            stmt = stmt.where(
                Transaction.date >= filters["date"]
            )
        if "type" in filters:
            stmt = stmt.where(
                Transaction.type == filters["type"]
            )

        rows = db.execute(stmt).mappings().all()

        return pd.DataFrame(
            rows,
            columns=["date", "amount", "category",
                     "type", "month", "year"]
        )


def style_fig(fig:Figure)->Figure:
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Instrument Sans, sans-serif", color="#f0e9fb"),
        colorway=["#b997ff", "#74e3b4", "#ff8fa0", "#ffd479", "#7cc4ff", "#e59bff"],
        margin=dict(l=40, r=20, t=20, b=40),
    )
    return fig

def by_category(df : pandas.DataFrame,type:int)->Figure:
    filtered = df[(df["type"]==type)]
    final = filtered[["category","amount"]]
    df_grouped = final.groupby('category', as_index=False)['amount'].sum()
    return style_fig(px.pie(df_grouped, values='amount', names='category'))
def balance_over_time(db, user : User,date)->Figure:
    df = read_file(user.id, db, date=date)
    df = df[df["date"]>=date]
    df = df.assign(change= -df["amount"] *df["type"])
    df = pd.DataFrame(df.groupby(["date"],as_index=False)["change"].sum())

    df = df.sort_values(by=["date"],ascending=False)

    df["net"] = df["change"].cumsum()+user.net_worth
    df = df[["net","date"]]
    newrow = {"date" : str(datetime.date.today()), "net": user.net_worth}
    df = pd.concat([pd.DataFrame([newrow]),df],ignore_index=False)
    return style_fig(px.line(df,x="date",y="net"))
def income_vs_expense(df: pd.DataFrame)->Figure: 
    filtered_income = df[(df["type"]==1)]
    filtered_expense = df[(df["type"]==0)] 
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
    return style_fig(fig)