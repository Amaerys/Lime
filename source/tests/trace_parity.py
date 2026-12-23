"""Step-through parity: the tracer gives the same steps in Brython (headless Chrome) as in CPython."""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from runner import trace_code
PROGS = [
 ("basic", "x = 3\ny = x * 2\nprint(x, y)\n", "", ""),
 ("alias", "a = [1, 2]\nb = a\nb.append(3)\nc = a[:]\nc.append(9)\nprint(a, c)\n", "", ""),
 ("loops", "total = 0\nfor i in range(3):\n    if i % 2 == 0:\n        total += i\nn = 3\nwhile n > 0:\n    n -= 1\nprint(total, n)\n", "", ""),
 ("rec", "def fact(n):\n    if n <= 1:\n        return 1\n    return n * fact(n - 1)\nprint(fact(4))\n", "", ""),
 ("dict", "d = {'a': [1], 'b': (2, 3)}\nd['c'] = d['a']\nd['a'].append(5)\nfor k in sorted(d):\n    print(k, d[k])\n", "", ""),
 ("err", "x = [1]\ny = x[3]\n", "", ""),
 ("comment", "# hi\nx = 1  # one\nif x:  # cond\n    y = (x +\n         2)\nelse:\n    y = 0\nprint(y)\n", "", ""),
 ("strs", "s = 'Brass Yard'\ncode = s.replace(' ', '')[:3].upper() + str(len(s))\nprint(code)\n", "", ""),
 ("check", "def double(x):\n    return x + x + 1\n", "check_eq('double(2)', lambda: ns['double'](2), 4)\n", "double(2)"),
 ("elif", "t = 38.5\nif t >= 39:\n    k = 'high'\nelif t >= 38:\n    k = 'fever'\nelse:\n    k = 'ok'\nprint(k)\n", "", ""),
 ("nested", "grid = [[0] * 2 for _ in range(2)]\ngrid[0][1] = 7\nprint(grid)\n", "", ""),
 ("return-none", "def f():\n    return\nr = f()\nprint(r)\n", "", ""),
]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8767), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
def norm(r):
    return [(s["s"], s["l"], [(f[0], f[1], f[2]) for f in s["f"]], s.get("ret"), s["o"], s.get("done"), s.get("err")) for s in r["steps"]]
async def main():
    bad = 0
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto("http://127.0.0.1:8767/lime/bt.html")
        await pg.wait_for_function("window.pyReady === true || window.__err", timeout=90000)
        for name, code, tests, focus in PROGS:
            c = json.loads(trace_code(code, tests, focus))
            r = json.loads(await pg.evaluate("([c,t,f]) => window.pyTrace(c,t,f)", [code, tests, focus]))
            same = norm(c) == norm(r) and c["out"] == r["out"]
            if not same:
                bad += 1
                print("DIFF", name)
                for x, y in zip(norm(c), norm(r)):
                    if x != y: print("  cpy", x); print("  bry", y); break
                if len(norm(c)) != len(norm(r)): print("  lens", len(norm(c)), len(norm(r)))
            else:
                print("ok  ", name, len(c["steps"]), "steps")
        await b.close()
    print("trace parity problems:", bad); sys.exit(1 if bad else 0)
asyncio.run(main())
