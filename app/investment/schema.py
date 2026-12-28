from enum import IntEnum

class Action(IntEnum):
    BUY = 1
    SELL = 2

class TradeError(Exception): 
    pass
