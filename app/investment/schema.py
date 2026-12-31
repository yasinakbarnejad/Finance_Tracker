from enum import IntEnum

class Action(IntEnum):
    BUY = 1
    SELL = 0

class TradeError(Exception): 
    pass
