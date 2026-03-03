#Calculate the days between two dates
from datetime import datetime


def days_between_dates(date1, date2):
    date_format = "%Y-%m-%d"
    a = datetime.strptime(date1, date_format)
    b = datetime.strptime(date2, date_format)
    delta = b - a
    return abs(delta.days)
