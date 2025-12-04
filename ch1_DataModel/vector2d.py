import math


class Vector:
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y

    def __repr__(self):
        return f'Vector({self.x!r},{self.y!r})'

    def __abs__(self):
        return math.hypot(self.x, self.y)


    def __bool__(self):
        return bool(abs(self))

    def __mul__(self, scala):
        x = self.x * scala
        y = self.y * scala
        return Vector(x, y)

    def __add__(self, other):
        x = self.x + other.x
        y = self.y + other.y
        return Vector(x, y)

if __name__ == '__main__':
    v1 = Vector(2,4)
    v2 = Vector(2,1)
    print(v1+ v2)

    print(v1 *3)
    print(abs(v1*3))