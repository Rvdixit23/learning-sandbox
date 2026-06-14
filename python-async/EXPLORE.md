1# Advanced Python Async Topics to Explore

Here is a list of advanced topics to build on your async Python understanding, complete with code templates you can implement and run inside this sandbox.

---

## 1. Running CPU-bound tasks (`asyncio.to_thread`)
As you learned, blocking operations (like heavy mathematical computations, image rendering, or massive string parsing) will freeze the single-threaded Event Loop.

### The Code to Try:
Create a file `explore_cpu.py` to see how you can safely delegate blocking work to a separate OS thread pool:

```python
import asyncio
import time

def cpu_heavy_calculation(n):
    # This blocks the thread it runs on!
    print(f"Starting heavy CPU task for {n}...")
    total = 0
    for i in range(n):
        total += i
    time.sleep(2)  # Mocks a CPU delay
    print(f"Finished heavy CPU task for {n}!")
    return total

async def periodic_printer():
    # This proves the event loop is NOT blocked!
    for i in range(5):
        print("...Event loop is free and running periodic tasks...")
        await asyncio.sleep(0.5)

async def main():
    # Run the heavy CPU task in a separate background thread pool
    task = asyncio.to_thread(cpu_heavy_calculation, 10_000_000)
    
    # Run them concurrently
    await asyncio.gather(task, periodic_printer())

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 2. Structured Concurrency (`asyncio.TaskGroup`)
Available in Python 3.11+, `TaskGroup` is the modern alternative to `asyncio.gather`. It implements structured concurrency, meaning if one task fails, all other active tasks in that group are safely cancelled.

### The Code to Try:
```python
import asyncio

async def fetch_success():
    await asyncio.sleep(1)
    print("Task 1 finished successfully!")

async def fetch_fail():
    await asyncio.sleep(0.5)
    print("Task 2 failed! Raising exception...")
    raise ValueError("Oops, connection failed!")

async def main():
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(fetch_success())
            tg.create_task(fetch_fail())
    except* ValueError as eg:
        # Note the 'except*' syntax in Python 3.11 to catch ExceptionGroups
        print(f"Caught group exception: {eg}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 3. Task Cancellation & Cleanup
You can cancel a running task using `task.cancel()`. The task will raise a `CancelledError` at its active `await` point, allowing you to catch it and clean up any database connections or open files.

### The Code to Try:
```python
import asyncio

async def listen_to_websocket():
    try:
        print("Listening to websocket...")
        while True:
            await asyncio.sleep(1)
            print("Received ping")
    except asyncio.CancelledError:
        print("Websocket task was cancelled! Closing socket connection gracefully...")
        # Clean up database or sockets here
        raise  # It is crucial to re-raise CancelledError to allow task teardown

async def main():
    task = asyncio.create_task(listen_to_websocket())
    await asyncio.sleep(3)  # Let it run for 3 seconds
    print("Cancelling websocket task...")
    task.cancel()
    
    try:
        await task
    except asyncio.CancelledError:
        print("Task is now fully dead.")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 4. Async Iterators & Generators (`async for` / `yield`)
Similar to regular Python generators, async generators allow you to stream data asynchronously (like reading lines from a huge log file or pulling paginated data from an API).

### The Code to Try:
```python
import asyncio

async def async_pager(pages):
    for page in range(1, pages + 1):
        await asyncio.sleep(1)  # Simulate API network delay
        yield f"Page {page} Data"

async def main():
    # Consume the async generator using 'async for'
    async for page_data in async_pager(3):
        print(f"Processed: {page_data}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 5. Async Context Managers (`async with`)
Allows you to execute asynchronous setup and teardown tasks (like opening and closing an API client session).

### The Code to Try:
```python
import asyncio

class AsyncDatabaseConnection:
    async def __aenter__(self):
        print("Connecting to database asynchronously...")
        await asyncio.sleep(1)  # Simulate DB connection latency
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        print("Closing database connection asynchronously...")
        await asyncio.sleep(0.5)

    async def query(self, sql):
        print(f"Executing: {sql}")
        return ["Row 1", "Row 2"]

async def main():
    async with AsyncDatabaseConnection() as db:
        rows = await db.query("SELECT * FROM users")
        print(f"Result: {rows}")

if __name__ == "__main__":
    asyncio.run(main())
```
