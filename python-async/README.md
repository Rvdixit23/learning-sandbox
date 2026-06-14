# Python Async Learning Journey

This document chronicles your journey exploring asynchronous programming in Python. It details the key concepts learned, the common confusions encountered, how they were resolved, and a runbook for executing the files in the sandbox.

---

## Part 1: The Learning Journey

### Milestone 1: Bridging Sync and Async (The `SyntaxError`)
* **The Code:** You called `print(await fetch_data())` at the top level of the script.
* **The Confusion:** Why did it fail with `SyntaxError: 'await' outside function`?
* **The Learning:**
  1. Python is compiled to bytecode first, then interpreted. During the compilation step, Python checks syntax rules. 
  2. The compiler enforces that `await` can only exist inside an `async def` function.
  3. To bridge synchronous execution and asynchronous execution, you must start the **Event Loop** using `asyncio.run(coroutine())`.

---

### Milestone 2: The Sequential `await` Pitfall
* **The Code:** You wrote:
  ```python
  result1 = await fetch_data() # 2 seconds
  result2 = await fetch_data() # 2 seconds
  ```
* **The Confusion:** Why is it still taking 4 seconds to run?
* **The Learning:** 
  * `await` acts like a synchronous blocking call for the *current* function. The function pauses execution and will not execute the next line of code until the awaited coroutine finishes.
  * To run them concurrently (taking only 2 seconds total), you must either use `asyncio.gather(task1, task2)` or wrap them in background tasks with `asyncio.create_task(coro)` before awaiting them.

---

### Milestone 3: Task Lifespan and Fire-and-Forget
* **The Code:** 
  ```python
  result = asyncio.create_task(fetch_data(True))
  print(result)
  ```
* **The Confusion:** Why did this print `<Task pending ...>` and exit instantly without printing the task's print statements or generating a warning?
* **The Learning:**
  * `asyncio.create_task()` registers the task on the event loop and returns a `Task` object *instantly* (non-blocking).
  * If the main program finishes execution, the event loop shuts down, and all pending tasks are killed immediately.
  * Python warns about unawaited *coroutine objects* (because they never run at all), but it does **not** warn about unawaited *Tasks* (because Python assumes "fire-and-forget" is a valid architectural choice).

---

### Milestone 4: The Garbage Collection (GC) Trap
* **The Code:**
  ```python
  asyncio.create_task(fetch_data(True))
  await asyncio.sleep(2) # main sleeps for 2s, task needs 3s
  gc.collect()
  ```
* **The Confusion:** Why was the task aborted and `"Completing the task...."` never printed?
* **The Learning:**
  * The event loop only holds **weak references** to running tasks so they don't leak memory after completion.
  * If you do not save the task to a variable (e.g. `task = asyncio.create_task(...)`), the task's reference count falls to `0` once the current block of code moves on.
  * When garbage collection runs (manually or automatically), Python deletes the Task object from memory, killing the background execution mid-flight.

---

### Milestone 5: Event Loop Chronology (Ready Queue vs Timer Queue)
* **The Code:**
  ```python
  asyncio.create_task(fetch_data(True)) # needs 3s sleep
  await asyncio.sleep(5) # main sleeps for 5s
  ```
* **The Confusion:** Why did `fetch_data` manage to wake up, complete, and print `"Completing the task...."` even though we only awaited `sleep(5)` in `main()`?
* **The Learning:**
  * The event loop is kept alive as long as the main task (`sleep(5)`) is pending.
  * While alive, the loop continuously monitors its **Timer Queue** (where both `sleep(3)` and `sleep(5)` reside).
  * At `t = 3.0s`, the timer for `fetch_data` expires. The loop moves it to the **Ready Queue**, runs it to completion, and then goes back to waiting until `t = 5.0s` to resume `main()`.

---

## Part 2: Async Sandbox Runbook

Use these steps to run and test these files inside the sandbox.

### Step 1: Activate the Environment
Navigate to the root of the sandbox and activate the virtual environment:
```bash
cd ~/learning-sandbox
source env/bin/activate
```

### Step 2: Run the Synchronous Baseline
Run the synchronous script to see blocking execution (takes 6 seconds total):
```bash
python python-async/sy.py
```

### Step 3: Run the Async Experiments
Run the async playground to observe concurrency and garbage collection behaviors:
```bash
python python-async/asy.py
```

### Step 4: Visualizing the Event Loop

Here are the flowcharts describing the inner workings of the Python Event Loop:

#### 1. Cooperative Multitasking Flow
This diagram documents how the event loop coordinates code execution. It picks a task from the **Ready Queue**, runs it, and checks for `await` expressions. If a task cooperatively yields (via `await`), it is paused and placed back in line; if it runs blockingly (without yielding), it hogs the thread until completion, highlighting why synchronous blocks freeze the program.

```mermaid
graph TD
    A[Start Event Loop] --> B[Pick Task from Queue]
    B --> C{Task Encounters await?}
    C -- Yes (Non-Blocking) --> D[Pause Task & Move to Queue End]
    C -- No / Blocks Thread --> E[Run Task to Completion]
    D --> B
    E --> F{Queue Empty?}
    F -- No --> B
    F -- Yes --> G[Close Event Loop]
```

#### 2. Network/Socket & Timer Loop Polling
This diagram explains how the event loop handles non-blocking waits. When no tasks are actively in the **Ready Queue**, the loop queries the operating system (using polling mechanisms like `epoll` or `kqueue`) for expired timers (like `asyncio.sleep`) or sockets containing incoming API data, moving them back to the **Ready Queue** as they fire.

```mermaid
graph TD
    A[Event Loop Check] --> B{Any Ready Tasks?}
    B -- Yes --> C[Run Ready Tasks]
    B -- No --> D{Any Timers Expired OR Sockets with Data?}
    D -- Timer Expired --> E[Move Timers to Ready]
    D -- Socket has Data --> F[Move Socket Task to Ready]
    E --> A
    F --> A
```
