import locale
import sys

expressions = """
locale.getpreferredencoding()
type(my_file)
my_file.encoding
sys.stdout.isatty()
sys.stdout.encoding
sys.stdin.isatty()
sys.stdin.encoding
sys.stderr.isatty()
sys.stderr.encoding
sys.getdefaultencoding()
sys.getfilesystemencoding()
"""

def main():
    my_file = open("my_file.txt", "w")
    for exp in expressions.split():
        result = eval(exp)
        print(f'{exp} => {result}')


if __name__ == "__main__":
    main()

