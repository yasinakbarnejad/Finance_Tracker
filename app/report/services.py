from typing import Literal
import pandas
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session
from plotly.graph_objects import Figure
from app.account.models import User
from app.account.schemas import Kind
from app.ledger.models import Transaction
from app.report.schema import ReportResponse
import numpy as np
import plotly.express as px
import pandas as pd
import datetime

def build(db, user_id: int, **filters) -> ReportResponse:
    df = read_file(user_id,db,**filters)
    return ReportResponse(income_vs_expense(df),by_category(df,Kind.OUT),by_category(df,Kind.IN))
     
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
def query_net(db:Session, user : User,date:datetime.date)->list[Transaction]:
    now = datetime.date.today()
    daily_changes_stmt = (
        select(
            Transaction.date,
            func.sum(
                case(
                    (Transaction.type == int(Kind.IN), Transaction.amount),
                    else_=-Transaction.amount,
                )
            ).label("change"),
        )
        .where(
            Transaction.user_id == user.id,
            Transaction.date > date,
            Transaction.date <= now,
        )
        .group_by(Transaction.date)
    )
    return db.execute(daily_changes_stmt).all()
def balance_over_time(db:Session, user : User,date:datetime.date,)->Figure:
    today = datetime.date.today()
    rows = query_net(db,user,date)
    days = [date + datetime.timedelta(days=i) for i in range((today - date).days + 1)]
    changes = {
        row.date: int(row.change or 0)
        for row in rows
    }
    current_balance = user.net_worth
    future_changes = 0
    balances = {}

    for day in reversed(days):
        balances[day] = current_balance - future_changes
        future_changes += changes.get(day, 0)

    df = pd.DataFrame({
        "date": days,
        "balance": [balances[day] for day in days],
    })
    return style_fig(px.line(df,x="date",y="balance"))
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