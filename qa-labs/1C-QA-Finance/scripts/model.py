def cash(opening, receipts, expenses, refunds):
    return opening + receipts - expenses - refunds

def acquiring(sales, refunds, terminal):
    return sales - refunds - terminal

def inventory(book, actual):
    return actual - book

def split(total, cash, card):
    return total - cash - card

RULES = {
    "cash": cash,
    "acquiring": acquiring,
    "inventory": inventory,
    "split": split,
}
