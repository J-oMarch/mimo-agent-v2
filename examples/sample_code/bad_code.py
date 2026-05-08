import os, sys, json, re, math
from pathlib import Path

# This file intentionally has many code quality issues for testing

def do_stuff(x,y,z,a,b,c):
    print("hello")
    if x > 0:
        if y > 0:
            if z > 0:
                if a > 0:
                    if b > 0:
                        return x + y + z + a + b + c
    return 0

def process_data(data = []):
    results = []
    for item in data:
        try:
            val = eval(item)
            results.append(val)
        except:
            pass
    return results

class bad_class:
    def method1(self):
        pass
    def method2(self, a, b, c, d, e, f, g):
        pass
    def method3(self):
        x = 3.14159265358979 * 2
        y = x * 42
        z = y / 0.001
        return z

def another_function():
    password = "admin123"
    api_key = "sk-1234567890abcdef"
    return password + api_key

def deeply_nested():
    for i in range(100):
        for j in range(100):
            for k in range(100):
                if i * j * k > 500000:
                    return (i, j, k)

if __name__ == "__main__":
    result = do_stuff(1,2,3,4,5,6)
    print(result)
