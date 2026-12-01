import time
import math
from urllib.request import urlopen

times = []

for i in range(100):
    start = time.perf_counter()
    with urlopen("http://127.0.0.1:5000/", timeout=10) as response:
        response.read()
        assert response.status == 200
    elapsed = (time.perf_counter() - start) * 1000
    times.append(elapsed)

times.sort()
p95 = times[math.ceil(0.95 * len(times)) - 1]

print("Requests completed:", len(times))
print("Successful responses: 100/100")
print(f"Average response: {sum(times)/len(times):.2f} ms")
print(f"Fastest response: {min(times):.2f} ms")
print(f"Slowest response: {max(times):.2f} ms")
print(f"P95 response time: {p95:.2f} ms")
