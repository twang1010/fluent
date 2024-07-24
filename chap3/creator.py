"""
>>> b1=dict(api=1,author='Doglas Hofstadter', type='book', title='Geodel, Escher,Bach')
>>> creater(b1)
['Doglas Hofstadter']
>>> from collections import OrderedDict
>>> b2 = OrderedDict(api=2,type='book', titile='Python in a nutshell',authors='Martelli Reavenscroft Holden'.split())
>>> creater(b2)
['Martelli', 'Reavenscroft', 'Holden']
>>> creater({'type':'book', 'pages':700})
Traceback (most recent call last):
...
ValueError: Invalid 'book' record:{'type': 'book', 'pages': 700}
>>> creater('Spam, spam, spam')
Traceback (most recent call last):
...
ValueError: Invalid record:'Spam, spam, spam'

// **xtra match doc test
>>> food = dict(category='ice cream', flavor='vanilla', cost=100)
>>> match food:
...     case {'category':'ice cream', **details}:
...         print(f'Ice cream deaytails:{details}')
Ice cream deaytails:{'flavor': 'vanilla', 'cost': 100}
"""


def creater(record:dict)->list:
    match record:
        case{'type':'book', 'api':2,'authors':[*names]}:
            return names
        case{'type':'book','api':1, 'author': name} :
            return [name]
        case {'type':'book'}:
            raise ValueError(f"Invalid 'book' record:{record!r}" )
        case {'type':'movie', 'director':name}:
            return [name]
        case _:
            raise ValueError(f'Invalid record:{record!r}')
